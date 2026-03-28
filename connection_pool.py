#!/usr/bin/env python3
"""Connection pool implementation."""
import sys,threading,queue,time
class Connection:
    _id=0
    def __init__(self):
        Connection._id+=1;self.id=Connection._id;self.created=time.monotonic();self.in_use=False
    def execute(self,sql): return f"[Conn-{self.id}] Result of: {sql}"
    def close(self): pass
    def __repr__(self): return f"Conn-{self.id}"
class ConnectionPool:
    def __init__(self,min_size=2,max_size=10,timeout=5):
        self.min_size=min_size;self.max_size=max_size;self.timeout=timeout
        self.pool=queue.Queue();self.size=0;self._lock=threading.Lock()
        for _ in range(min_size): self._create()
    def _create(self):
        c=Connection();self.pool.put(c);self.size+=1;return c
    def acquire(self):
        try: return self.pool.get(timeout=self.timeout)
        except queue.Empty:
            with self._lock:
                if self.size<self.max_size: c=Connection();self.size+=1;return c
            raise TimeoutError("Pool exhausted")
    def release(self,conn): self.pool.put(conn)
    def stats(self): return f"size={self.size}, available={self.pool.qsize()}"
def main():
    pool=ConnectionPool(min_size=2,max_size=5)
    print(f"Initial: {pool.stats()}")
    conns=[]
    for i in range(4):
        c=pool.acquire();conns.append(c)
        print(f"  Acquired {c}: {pool.stats()}")
    print(f"\n{conns[0].execute('SELECT * FROM users')}")
    for c in conns: pool.release(c)
    print(f"\nAfter release all: {pool.stats()}")
if __name__=="__main__": main()
