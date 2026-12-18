import os
import sys
import heapq

def solve_all():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    if not in_dir:
        in_dir = "input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = "output"

    file_mode = False
    try:
        if os.path.exists(in_dir) and os.path.isdir(in_dir):
            file_mode = True
    except Exception:
        file_mode = False

    files_to_process = []
    if file_mode:
        try:
            try:
                entries = sorted(os.listdir(in_dir))
            except Exception:
                entries = []
            for name in entries:
                full_path = os.path.join(in_dir, name)
                if not name.endswith(".in"):
                    continue
                if name.endswith(" .in"):
                    continue
                try:
                    if os.path.islink(full_path):
                        if not os.path.exists(full_path):
                            continue
                    if os.path.isfile(full_path):
                        files_to_process.append((name, full_path))
                except Exception:
                    continue
        except Exception:
            file_mode = False

    if file_mode and not files_to_process:
        file_mode = False

    if file_mode:
        try:
            os.makedirs(out_dir, exist_ok=True)
        except Exception:
            pass
        for name, full_path in files_to_process:
            out_name = name[:-3] + ".out"
            out_path = os.path.join(out_dir, out_name)
            try:
                with open(full_path, "rb") as f:
                    data = f.read()
            except Exception:
                data = b""
            result_bytes = process_data(data)
            try:
                with open(out_path, "wb") as f:
                    f.write(result_bytes)
            except Exception:
                pass
    else:
        try:
            data = sys.stdin.buffer.read()
        except Exception:
            data = b""
        sys.stdout.buffer.write(process_data(data))

def process_data(data):
    if not data:
        return b""
    if data.startswith(b"\xef\xbb\xbf"):
        data = data[3:]
    
    return process_pure_python(data)

def process_pure_python(data):
    tokens = data.split()
    if not tokens:
        return b""
    
    it = iter(tokens)
    try:
        T = int(next(it))
    except Exception:
        return b""
    
    out_append = []
    
    for _ in range(T):
        try:
            N = int(next(it))
            M = int(next(it))
            S = int(next(it))
        except Exception:
            break
            
        hubs = []
        for _ in range(S):
            try:
                hubs.append(int(next(it)))
            except Exception:
                pass
                
        adj = [[] for _ in range(N)]
        for _ in range(M):
            try:
                u = int(next(it))
                v = int(next(it))
                w = int(next(it))
                if 0 <= u < N and 0 <= v < N and w >= 0:
                    adj[u].append((v, w))
            except Exception:
                pass
                
        dist = {}
        heap = []
        for h in hubs:
            if 0 <= h < N and h not in dist:
                dist[h] = 0
                heap.append((0, h))
        
        heapq.heapify(heap)
        
        pop = heapq.heappop
        push = heapq.heappush
        get_dist = dist.get
        
        while heap:
            d, u = pop(heap)
            if d > get_dist(u, -1):
                continue
            for v, w in adj[u]:
                nd = d + w
                if v not in dist or nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))
                    
        out_append.append(f"{len(dist)} {sum(dist.values())}\n")
        
    return "".join(out_append).encode("utf-8")

if __name__ == "__main__":
    solve_all()
