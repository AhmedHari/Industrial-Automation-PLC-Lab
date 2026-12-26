"""Discrete PLC-scan model for a fictional desktop sorting station, not real control."""
from dataclasses import dataclass,asdict
from enum import Enum
import json

class State(str,Enum):
    IDLE="IDLE"
    RUNNING="RUNNING"
    SORTING="SORTING"
    FAULT="FAULT"

@dataclass(frozen=True)
class Inputs:
    start:bool=False
    stop:bool=False
    guard_closed:bool=True
    part_present:bool=False
    reject:bool=False
    part_exited:bool=False
    reset:bool=False

class Controller:
    def __init__(self,timeout_scans=5):
        if type(timeout_scans) is not int or timeout_scans<1:raise ValueError("positive scan count")
        self.timeout=timeout_scans;self.state=State.IDLE;self.age=0
        self.fault="";self.accepted=0;self.rejected=0
        self.pending_reject=False;self.prior_start=False;self.prior_present=False;self.prior_exit=False

    def scan(self,i):
        if any(type(v) is not bool for v in asdict(i).values()):raise ValueError("boolean input image required")
        start_edge=i.start and not self.prior_start
        present_edge=i.part_present and not self.prior_present
        exit_edge=i.part_exited and not self.prior_exit
        self.prior_start=i.start;self.prior_present=i.part_present;self.prior_exit=i.part_exited
        # Training model only: deliberately not a certified safety circuit.
        if not i.guard_closed:
            self.state=State.FAULT;self.fault="GUARD_OPEN"
        elif self.state==State.FAULT:
            if i.reset and not i.start and not i.stop and not i.part_present:
                self.state=State.IDLE;self.fault="";self.age=0;self.pending_reject=False
        elif i.stop:
            self.state=State.IDLE;self.age=0;self.pending_reject=False
        elif self.state==State.IDLE:
            if start_edge and not i.part_present and not i.part_exited:self.state=State.RUNNING
        elif self.state==State.RUNNING:
            if present_edge:
                self.state=State.SORTING;self.pending_reject=i.reject;self.age=0
        elif self.state==State.SORTING:
            self.age+=1
            if exit_edge:
                if self.pending_reject:self.rejected+=1
                else:self.accepted+=1
                self.state=State.RUNNING;self.age=0;self.pending_reject=False
            elif self.age>=self.timeout:
                self.state=State.FAULT;self.fault="PART_TIMEOUT"
        return self.outputs()

    def outputs(self):
        return {"state":self.state.value,"conveyor_enable":self.state in (State.RUNNING,State.SORTING),
                "reject_gate":self.state==State.SORTING and self.pending_reject,
                "alarm":self.fault,"accepted":self.accepted,"rejected":self.rejected,
                "sorting_age_scans":self.age}

def run_demo():
    c=Controller(3)
    steps=[("start",Inputs(start=True)),("good part",Inputs(part_present=True)),("exit",Inputs(part_exited=True)),
           ("reject part",Inputs(part_present=True,reject=True)),("wait",Inputs()),("exit reject",Inputs(part_exited=True)),
           ("jam part",Inputs(part_present=True)),("wait 1",Inputs()),("wait 2",Inputs()),("wait 3",Inputs()),
           ("reset",Inputs(reset=True)),("new start",Inputs(start=True)),("guard open",Inputs(guard_closed=False))]
    return [{"label":label,"inputs":asdict(i),**c.scan(i)} for label,i in steps]

if __name__=="__main__":print(json.dumps(run_demo(),indent=2))
