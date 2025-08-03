import sys
from fractions import Fraction
from math import gcd
from functools import reduce
from decimal import Decimal, getcontext

getcontext().prec = 10 # decimal percision

class Task:
    def __init__(self, id, execution_time, period, deadline):
        self.id = id
        self.execution_time = Decimal(str(execution_time))
        self.period = Decimal(str(period))
        self.deadline = Decimal(str(deadline))
        self.remaining_time = Decimal('0')
        self.next_release = Decimal('0')
        self.preemption_count = 0

def rate_monotonic_simulation(tasks, hyperperiod):
    # sort tasks by RM
    tasks.sort(key=lambda t: t.period)

    current_time = Decimal('0')
    time_step = Decimal('0.001')  # ajust step according to percision
    hyperperiod = Decimal(str(hyperperiod))
    running_task = None
    schedulable = True
    
    # release all tasks at time 0
    for task in tasks:
        task.next_release = task.period
        task.remaining_time = task.execution_time
    
    while current_time < hyperperiod:
        # 1. check if tasks need to be released within current time_step
        for task in tasks:
            if abs(current_time - task.next_release) < time_step/2:
                # new task release
                if task.remaining_time > 0:
                    # previous task has not finished, schedule fail
                    schedulable = False
                    return schedulable, [t.preemption_count for t in tasks]
                    
                task.remaining_time = task.execution_time
                task.next_release += task.period
        
        # 2. choose the highest priority task
        ready_tasks = [t for t in tasks if t.remaining_time > 0]
        if not ready_tasks:
            current_time += time_step
            running_task = None
            continue
            
        highest_priority_task = ready_tasks[0]
        
        # 3. check if preemption is needed
        if running_task != highest_priority_task:
            if running_task is not None:
                # current running task is preempted
                running_task.preemption_count += 1
            
            running_task = highest_priority_task
        
        # 4. execute running task
        if running_task:
            execution_amount = min(time_step, running_task.remaining_time)
            running_task.remaining_time -= execution_amount
            if running_task.remaining_time <= 0:
                running_task = None
                
        current_time += time_step

    # after hyperperiod check again if all tasks are finished
    for task in tasks:
        if task.remaining_time > 0:
            schedulable = False

    # return the tasks preemptions tasks in the order of task id
    tasks.sort(key=lambda t: t.id)
    return schedulable, [task.preemption_count for task in tasks]

def parse_tasks_from_file(filename):
    tasks = []
    id = 0
    with open(filename, 'r') as f:
        for line in f:
            line = line.strip()
            if line:
                execution_time, period, deadline = map(float, line.split(','))
                tasks.append(Task(id, execution_time, period, deadline))
                id += 1
    return tasks


def lcm(a, b):
    return abs(a * b) // gcd(a, b)

def hyperperiod_fractions(periods):
    # Convert to fractions
    fractions = [Fraction(p).limit_denominator() for p in periods]
    
    # Get numerators and denominators
    numerators = [f.numerator for f in fractions]
    denominators = [f.denominator for f in fractions]
    
    # LCM of numerators / GCD of denominators
    lcm_num = reduce(lcm, numerators)
    gcd_den = reduce(gcd, denominators)
    
    return lcm_num / gcd_den

if __name__ ==  "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 main.py <input_file>")
        sys.exit(1)
    
    filename = sys.argv[1]
    
    try:
        tasks = parse_tasks_from_file(filename)
        
        periods = [task.period for task in tasks]
        hyperperiod = hyperperiod_fractions(periods)
        
        schedulable, preemption_counts = rate_monotonic_simulation(tasks, hyperperiod)
        
        if schedulable:
            print("1")
            print(",".join(map(str, preemption_counts)))
        else:
            print("0")
            print()
            
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)



