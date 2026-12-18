import os
import sys

def solve_data(raw):
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    
    if len(raw) >= 2500000:
        try:
            import numpy as np
            arr = np.fromstring(raw, dtype=np.int64, sep=" ")
            if arr.size > 0:
                pos = 0
                T = int(arr[pos])
                pos += 1
                out_lines = []
                for _ in range(T):
                    N = int(arr[pos])
                    M = int(arr[pos+1])
                    S = int(arr[pos+2])
                    pos += 3
                    
                    if S > 0:
                        hubs = arr[pos:pos+S]
                        pos += S
                    else:
                        hubs = np.array([], dtype=np.int64)
                        
                    if M > 0:
                        edges = arr[pos:pos+3*M].reshape(M, 3)
                        pos += 3*M
                    else:
                        edges = np.empty((0, 3), dtype=np.int64)
                        
                    used_scipy = False
                    if arr.size > 450000 and M > 0:
                        wmax = int(edges[:, 2].max()) if M > 0 else 0
                        if wmax * max(N - 1, 1) < 9007199254740992:
                            try:
                                from scipy.sparse import csr_matrix
                                from scipy.sparse.csgraph import dijkstra
                                
                                order = np.argsort(edges[:, 0], kind="quicksort")
                                se = edges[order]
                                
                                unique_hubs = np.unique(hubs) if S > 0 else np.array([], dtype=np.int64)
                                s_eff = unique_hubs.size
                                
                                src_nodes = np.concatenate([se[:, 0], np.full(s_eff, N, dtype=np.int64)])
                                tgt_nodes = np.concatenate([se[:, 1], unique_hubs])
                                wts = np.concatenate([se[:, 2], np.zeros(s_eff, dtype=np.int64)])
                                
                                counts = np.bincount(src_nodes, minlength=N+1)
                                indptr = np.zeros(N+2, dtype=np.int64)
                                indptr[1:] = np.cumsum(counts)
                                
                                g = csr_matrix((wts, tgt_nodes, indptr), shape=(N+1, N+1))
                                d = dijkstra(g, directed=True, indices=N, unweighted=False, limit=float('inf'))
                                
                                dn = d[:N]
                                finite = np.isfinite(dn)
                                count = int(finite.sum())
                                total = sum(dn[finite].astype(np.int64).tolist()) if count > 0 else 0
                                out_lines.append(f"{count} {total}")
                                used_scipy = True
                            except Exception:
                                pass
                                
                    if not used_scipy:
                        if M > 0:
                            order = np.argsort(edges[:, 0], kind="quicksort")
                            se = edges[order]
                            deg = np.bincount(se[:, 0], minlength=N)
                            offsets = np.zeros(N + 1, dtype=np.int64)
                            offsets[1:] = np.cumsum(deg)
                            dsts = se[:, 1].tolist()
                            wts = se[:, 2].tolist()
                        else:
                            offsets = [0] * (N + 1)
                            dsts = []
                            wts = []
                            
                        import heapq
                        dist = [float('inf')] * N
                        heap = []
                        
                        for h in hubs:
                            hu = int(h)
                            if 0 <= hu < N and dist[hu] == float('inf'):
                                dist[hu] = 0.0
                                heapq.heappush(heap, (0.0, hu))
                                
                        while heap:
                            d_u, u = heapq.heappop(heap)
                            if d_u > dist[u]:
                                continue
                            start = offsets[u]
                            end = offsets[u+1]
                            for i in range(start, end):
                                v = dsts[i]
                                w = wts[i]
                                nd = d_u + w
                                if nd < dist[v]:
                                    dist[v] = nd
                                    heapq.heappush(heap, (nd, v))
                                    
                        finite_dists = [int(x) for x in dist if x != float('inf')]
                        count = len(finite_dists)
                        total = sum(finite_dists)
                        out_lines.append(f"{count} {total}")
                return "\n".join(out_lines) + "\n"
        except Exception:
            pass

    try:
        tokens = [int(x) for x in raw.split()]
    except Exception:
        return ""
        
    if not tokens:
        return ""
        
    import heapq
    it = iter(tokens)
    try:
        T = next(it)
    except StopIteration:
        return ""
        
    out_lines = []
    for _ in range(T):
        try:
            N = next(it)
            M = next(it)
            S = next(it)
        except StopIteration:
            break
            
        hubs = [next(it) for _ in range(S)]
        
        adj = [[] for _ in range(N)]
        for _ in range(M):
            u = next(it)
            v = next(it)
            w = next(it)
            adj[u].append((v, w))
            
        dist = [float('inf')] * N
        heap = []
        for h in hubs:
            if 0 <= h < N and dist[h] == float('inf'):
                dist[h] = 0.0
                heapq.heappush(heap, (0.0, h))
                
        while heap:
            d_u, u = heapq.heappop(heap)
            if d_u > dist[u]:
                continue
            for v, w in adj[u]:
                nd = d_u + w
                if nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(heap, (nd, v))
                    
        finite_dists = [int(x) for x in dist if x != float('inf')]
        count = len(finite_dists)
        total = sum(finite_dists)
        out_lines.append(f"{count} {total}")
        
    return "\n".join(out_lines) + "\n"

def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    
    in_files = []
    try:
        if os.path.isdir(input_dir):
            in_files = sorted([e.name for e in os.scandir(input_dir) if e.name.endswith(".in") and e.is_file()])
    except Exception:
        pass
        
    if in_files:
        os.makedirs(output_dir, exist_ok=True)
        for name in in_files:
            in_path = os.path.join(input_dir, name)
            base = name[:-3]
            out_path = os.path.join(output_dir, base + ".out")
            try:
                with open(in_path, "rb") as f:
                    raw = f.read()
                res = solve_data(raw)
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(res)
            except Exception:
                try:
                    with open(out_path, "w", encoding="utf-8") as f:
                        f.write("")
                except Exception:
                    pass
    else:
        raw = sys.stdin.buffer.read()
        res = solve_data(raw)
        sys.stdout.write(res)

if __name__ == "__main__":
    main()
