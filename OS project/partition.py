from collections import deque

processes = [
    ["P1", 0, 5, 10],
    ["P2", 1, 20, 10],
    ["P3", 2, 10, 12],
    ["P4", 3, 10, 12],
    ["P5", 4, 5, 12],
    ["P6", 5, 5, 12],
    ["P7", 6, 1, 22],
]

for p in processes:
    p.extend([None, None, None])

total_mem = int(input("Enter total memory (MB): "))
os_mem = int(input("Enter OS memory (MB): "))
free_mem = total_mem - os_mem

sizes = list(map(int, input(
    f"Enter partition sizes (sum = {free_mem} MB): "
).split()))

if sum(sizes) != free_mem:
    print("ERROR: Partition sizes do not match free memory!")
    exit()

partitions = []
for s in sizes:
    partitions.append({"size": s, "free": True, "process": None})

queue_type = input("Queue type (single / multi): ").strip().lower()
algo = input("Algorithm (first / best / next): ").strip().lower()

def find_partition(mem, last):
    valid = [i for i, p in enumerate(partitions)
             if p["free"] and p["size"] >= mem]

    if not valid:
        return None, last

    if algo == "first":
        return valid[0], valid[0]

    if algo == "best":
        idx = min(valid, key=lambda i: partitions[i]["size"] - mem)
        return idx, idx

    # next fit
    n = len(partitions)
    i = last
    for _ in range(n):
        if i in valid:
            return i, i
        i = (i + 1) % n

    return None, last

time = 0
last_index = 0
finished = []
running = 0

processes.sort(key=lambda x: x[1])

if queue_type == "single":
    waiting = deque()
else:
    waiting = [deque() for _ in partitions]

while True:
    allocated = False

    while processes and processes[0][1] <= time:
        p = processes.pop(0)
        if queue_type == "single":
            waiting.append(p)
        else:
            for i, part in enumerate(partitions):
                if part["size"] >= p[3]:
                    waiting[i].append(p)
                    break

    for part in partitions:
        if not part["free"] and part["process"][5] == time:
            part["free"] = True
            part["process"] = None
            running -= 1

    if queue_type == "single":
        for _ in range(len(waiting)):
            p = waiting[0]
            idx, last_index = find_partition(p[3], last_index)
            if idx is None:
                break
            waiting.popleft()
            p[4] = time
            p[5] = time + p[2]
            p[6] = idx
            partitions[idx]["free"] = False
            partitions[idx]["process"] = p
            finished.append(p)
            running += 1
            allocated = True
    else:
        for i, q in enumerate(waiting):
            if q and partitions[i]["free"]:
                p = q.popleft()
                p[4] = time
                p[5] = time + p[2]
                p[6] = i
                partitions[i]["free"] = False
                partitions[i]["process"] = p
                finished.append(p)
                running += 1
                allocated = True

    if not processes and running == 0 and not allocated:
        break

    time += 1

print("\nProcess | Arrival | Start | Finish | Partition")
print("----------------------------------------------")
for p in finished:
    print(f"{p[0]:6} | {p[1]:7} | {p[4]:5} | {p[5]:6} | {p[6]}")

avg_response = sum(p[5] - p[1] for p in finished) / len(finished)
throughput = len(finished) / max(p[5] for p in finished)

used_mem = sum(p[3] for p in finished)
part_mem = sum(partitions[p[6]]["size"] for p in finished)
mem_util = used_mem / part_mem

print("\nAverage Response Time:", avg_response)
print("Throughput:", throughput)
print("Memory Utilization:", mem_util)