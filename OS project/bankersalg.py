import numpy as np

def detectionDeadlock(allocation_dict, requests_dict, available):
    finished = {p: False for p in allocation_dict.keys()}
    safeSequence = []
    flag = True

    while flag:
        flag = False
        for p in allocation_dict.keys():
            if not finished[p] and all(np.array(requests_dict[p]) <= available):
                available = available + np.array(allocation_dict[p])
                safeSequence.append(p)
                finished[p] = True
                flag = True

    deadlocked = [p for p, done in finished.items() if not done]

    if len(deadlocked) == 0:
        return False, safeSequence
    else:
        return True, deadlocked

def strategies(deadlocks, allocation_dict, strategy):
    if strategy == "CPU":
        return max(deadlocks, key=lambda p: allocation_dict[p][0])
    elif strategy == "RAM":
        return max(deadlocks, key=lambda p: allocation_dict[p][1])
    elif strategy == "DISC":
        return max(deadlocks, key=lambda p: allocation_dict[p][2])
    elif strategy == "IO":
        return max(deadlocks, key=lambda p: allocation_dict[p][3] + allocation_dict[p][4])
    elif strategy == "MaxFree":
        return max(deadlocks, key=lambda p: sum(allocation_dict[p]))
    elif strategy == "Throughput":
        return min(deadlocks, key=lambda p: sum(allocation_dict[p]))
    elif strategy == "Weighted":
        scores = {p: (0.5 * allocation_dict[p][0] +
                      0.3 * (allocation_dict[p][1]) +
                      0.2 * (allocation_dict[p][2]))
                  for p in deadlocks}
        return max(scores, key=scores.get)
    return deadlocks[0]

def process_termination_all(allocation_dict, requests_dict, available, deadlocks):
    for k in list(allocation_dict.keys()):
        if k in deadlocks:
            available = available + np.array(allocation_dict[k])
            allocation_dict.pop(k)

    requests_dict = {k: v for k, v in requests_dict.items() if k not in deadlocks}

    return detectionDeadlock(allocation_dict, requests_dict, available)

def process_termination_strategy(allocation_dict, requests_dict, available, deadlocks, strategy):
    victims = []
    while True:
        po = strategies(deadlocks, allocation_dict, strategy)
        victims.append(po)

        available = available + np.array(allocation_dict[po])
        allocation_dict.pop(po)
        requests_dict.pop(po)

        d, ls = detectionDeadlock(allocation_dict, requests_dict, available)

        if not d:
            return ls, victims
        else:
            deadlocks = ls

def resource_preemption(allocation_dict, requests_dict, available, strategy, max_preemptions=2):
    victims = []
    execs = []
    preempt_count = {p: 0 for p in allocation_dict.keys()}

    while True:
        deadlock, ls = detectionDeadlock(allocation_dict, requests_dict, available)

        if not deadlock:
            execs.extend(ls)
            break

        victim = strategies(ls, allocation_dict, strategy)

        if preempt_count[victim] >= max_preemptions:
            remaining = [p for p in ls if preempt_count[p] < max_preemptions]
            if remaining:
                victim = strategies(remaining, allocation_dict, strategy)
            else:
                raise Exception("Deadlock cannot be resolved: all processes reached max preemptions")
            
        available += np.array(allocation_dict[victim])
        requests_dict[victim] = np.array(allocation_dict[victim]) + np.array(requests_dict[victim])
        allocation_dict[victim] = [0] * len(allocation_dict[victim])
        preempt_count[victim] += 1
        victims.append(victim)

    return execs , victims

def prevention_allocate(allocation_dict, requests_dict, available, process, req):
    req = np.array(req)
    if any(req > available):
        return False, allocation_dict, requests_dict, available
    new_available = available - req
    new_allocation = allocation_dict.copy()
    new_requests = requests_dict.copy()
    new_allocation[process] = list(np.array(new_allocation[process]) + req)
    new_requests[process] = list(np.array(new_requests[process]) - req)
    deadlock, _ = detectionDeadlock(new_allocation, new_requests, new_available)
    if deadlock:
        return False, allocation_dict, requests_dict, available
    return True, new_allocation, new_requests, new_available

ava_resourse = ["CPU", "RAM", "Disk", "I/O1", "I/O2"]

resource = []
print("Enter the number of resources you have:")
for r in ava_resourse:
    resource.append(int(input(f"{r}: ")))
resource = np.array(resource)

n = int(input("How many processes do you have? "))

max_matrix = []
print("Enter the Max of resources needed for each process:")
for i in range(n):
    row = list(map(int, input().split()))
    max_matrix.append(row)
max_matrix = np.array(max_matrix)

allocation = {}
allocation_matrix = []
print("Enter the allocated resources for each process:")
for i in range(n):
    row = list(map(int, input().split()))
    allocation[f"p{i}"] = row
    allocation_matrix.append(row)
allocation_matrix = np.array(allocation_matrix)

requests = max_matrix - allocation_matrix
requests = {f"p{i}": v for i, v in enumerate(requests)}

process_names = list(allocation.keys())
allocation_arry = np.array([allocation[p] for p in process_names])
available = resource - np.sum(allocation_arry, axis=0)

d, ls = detectionDeadlock(allocation, requests, available)

if not d:
    print("\nSafe sequence:", " ".join(ls))

else:
    print("\n--- Methods for resolving or preventing deadlock ---")
    print("1) Remove all deadlocked processes")
    print("2) Remove processes using strategy")
    print("3) Resource preemption")
    print("4) Prevention (Banker's Safety Check)")

    choice = input("Select number: ").strip()

    if choice == "1":
        d, ls = process_termination_all(allocation, requests, available, ls)
        print("Safe sequence:", " ".join(ls))

    elif choice == "2" or choice == "3":
        print("Select Strategy:")
        print("1) CPU")
        print("2) RAM")
        print("3) DISC")
        print("4) I/O")
        print("5) Throughput")
        print("6) MaxFree")
        print("7) Weighted")

        ch = input("Strategy: ").strip()
        strategy = {
            "1": "CPU",
            "2": "RAM",
            "3": "DISC",
            "4": "IO",
            "5": "Throughput",
            "6": "MaxFree",
            "7": "Weighted"
        }.get(ch)

        if choice == "2":
            ls, victims = process_termination_strategy(allocation, requests, available, ls, strategy)
            print("Safe sequence:", " ".join(ls))
            print("Victims:", " ".join(victims))
        else:
            execs, victims = resource_preemption(allocation, requests, available, strategy)
            print("Safe sequence:", " ".join(execs) , "\nvictims:", " ".join(victims))

    elif choice == "4":
        process_name = input("Enter the process name (e.g., p0, p1, ...): ").strip()
        if process_name not in allocation.keys():
            print("Invalid process name!")
        else:
            req = list(map(int, input(f"Enter the requested resources for {process_name} (space-separated): ").split()))
            
            ok, allocation, requests, available = prevention_allocate(allocation, requests, available, process_name, req)
            
            if ok:
                print(f"\nRequest of {process_name} is SAFE.")
            else:
                print(f"\nRequest of {process_name} is UNSAFE.")