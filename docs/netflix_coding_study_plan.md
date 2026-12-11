# Netflix Technical Coding Round: Study Plan (Java / Python)

Dec 6, 2026 · @Arunesh Mishra

## What the round looks like

Expect a 45 to 60 minute live session in a shared editor, built around one practical problem that grows in stages, judged like a pull request from a teammate. Netflix sets the format per team, so confirm the details with your recruiter; everything below comes from third-party candidate reports, not from Netflix.

| Aspect | What candidates report | Source |
| --- | --- | --- |
| Length and tool | 60 minutes with a senior engineer, usually CoderPad or similar | [designgurus](https://designgurus.substack.com/p/netflix-system-design-interview-how) |
| Shape | One question in two parts; if you finish tests and edge cases early, it extends into scale or distributed-systems discussion | [interviewing.io](https://interviewing.io/netflix-interview-questions) |
| Style | Practical engineering problems over puzzle-style algorithms; some teams use medium algorithm questions with a practical twist | [designgurus](https://designgurus.substack.com/p/netflix-system-design-interview-how), [interviewing.io](https://interviewing.io/netflix-interview-questions) |
| Evaluation | Production quality: clear naming, error handling, edge cases | [designgurus](https://designgurus.substack.com/p/netflix-system-design-interview-how) |
| Language deep dive | Possible follow-up on a language skill, such as multithreading on a Java team | [interviewing.io](https://interviewing.io/netflix-interview-questions) |

Problems candidates have reported, with the follow-ups that came after:

| Problem | Reported follow-ups | Source |
| --- | --- | --- |
| Rate limiter | Token bucket and sliding-window variants; replacing a global lock with sharded locks or atomics; making it distributed | [2026 loop write-up](https://dev.to/interviewshow-cs/netflix-sde-interview-experience-2026-full-interview-loop-breakdown-core-coding-questions-17mc) |
| LRU cache | Why a doubly linked list, why not a heap, how to make it thread-safe | same |
| Merge K sorted lists | Heap tie-breaking on equal values | same |
| In-memory file system | Global vs fine-grained locking, large files, permissions, error handling | same |
| Read-write lock | Concurrency patterns | Glassdoor report, search excerpt only |
| Metadata cache, data pipeline | Named as typical | [designgurus](https://designgurus.substack.com/p/netflix-system-design-interview-how) |

Three conclusions drive the plan:

1. **The first version is the easy part.** The grade comes from the follow-ups: concurrency, changed requirements, scale.
2. **Concurrency is the most repeated theme.** Nearly every reported problem ends with "now make it thread-safe".
3. **For this team, expect a serving flavor.** Rate limiting, caching, batching, routing and load shedding are the team's daily work, so they are the likeliest practical problems.

## Java or Python

Pick the language in which you write correct code fastest without looking anything up, and decide by the end of day 1. If the two are close, choose Java: the posting prefers it, the team's serving layer runs on the JVM, and the concurrency follow-ups map directly onto `java.util.concurrent`.

|  | Java | Python |
| --- | --- | --- |
| Speed of writing | Slower; more ceremony | Fastest; least typing |
| Concurrency follow-ups | Strong: real threads, rich primitives, clear memory model | Workable with `threading`, but you must explain the GIL and its limits |
| Signal for this team | Matches the stack; shows you can work in their codebase | Neutral; fine for the algorithm, weaker if they probe JVM depth |
| Risk | Rust on syntax and generics under time pressure | An interviewer on a JVM team steering into Java-specific questions anyway |

A 20-minute test settles it: implement a thread-safe LRU cache with TTL in each language, timed, with no references. Use whichever came out cleaner. Then drill only that language, and keep the other for reading knowledge.

Whichever you choose, be ready to answer "how would this differ in the other language?" for locks, atomics and thread pools.

## Environment setup

Set up so that practice feels like the interview: one file, standard library only, tests you write yourself, no autocomplete. About 45 minutes on day 1. Commands assume macOS or Linux; check each tool's site if a command has changed.

### Java

Install a current LTS JDK (21 or newer). SDKMAN makes switching versions easy:

```bash
curl -s "https://get.sdkman.io" | bash
sdk list java            # pick a 21.x Temurin build from the list
sdk install java <identifier-from-list>
java -version
```

Run a single file directly, with no build tool. `-ea` turns on `assert`:

```bash
java -ea Solution.java
```

Starter template, saved as `templates/Solution.java`. Tests live in `main`, because a shared pad may not have JUnit:

```java
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import java.util.concurrent.locks.*;
import java.util.function.*;

public class Solution {

    // --- solution goes here ---

    public static void main(String[] args) throws Exception {
        check(1 + 1 == 2, "sanity");
        System.out.println("all tests passed");
    }

    static void check(boolean cond, String name) {
        if (!cond) throw new AssertionError("FAILED: " + name);
        System.out.println("ok: " + name);
    }
}
```

Concurrency test harness to memorize. It starts N threads at the same instant and waits for all of them:

```java
static void runConcurrently(int threads, Runnable task) throws Exception {
    ExecutorService pool = Executors.newFixedThreadPool(threads);
    CountDownLatch start = new CountDownLatch(1);
    List<Future<?>> futures = new ArrayList<>();
    for (int i = 0; i < threads; i++) {
        futures.add(pool.submit(() -> {
            start.await();
            task.run();
            return null;
        }));
    }
    start.countDown();
    for (Future<?> f : futures) f.get(5, TimeUnit.SECONDS);
    pool.shutdown();
}
```

Editor: IntelliJ IDEA Community or VS Code with the Java extension pack is fine for days 1 to 3. From day 4, turn completion off or use a plain editor, since a shared pad gives you little help.

### Python

Use Python 3.12 or newer. A virtual environment with pytest is enough:

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
pip install pytest
```

Starter template, saved as `templates/solution.py`. It runs its own tests with no pytest, as a pad would:

```python
from __future__ import annotations

import heapq
import threading
import time
from collections import OrderedDict, defaultdict, deque
from dataclasses import dataclass, field

# --- solution goes here ---


def test_sanity() -> None:
    assert 1 + 1 == 2


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok:", name)
    print("all tests passed")
```

Run with `python solution.py`, or `pytest solution.py` locally.

### The injectable clock

Rate limiters, TTL caches and schedulers all depend on time. Never call the system clock inside the logic; pass a clock in, so tests can move time forward instantly. Interviewers notice this.

```java
// Java: production passes System::nanoTime, tests pass a fake
class TokenBucket {
    private final LongSupplier nanoClock;
    TokenBucket(long capacity, double refillPerSec, LongSupplier nanoClock) { /* ... */ this.nanoClock = nanoClock; }
}
AtomicLong fakeNow = new AtomicLong();
TokenBucket bucket = new TokenBucket(10, 5.0, fakeNow::get);
fakeNow.addAndGet(TimeUnit.SECONDS.toNanos(1));   // advance one second
```

```python
# Python: default to time.monotonic, override in tests
class TokenBucket:
    def __init__(self, capacity: int, refill_per_sec: float, clock=time.monotonic):
        self._clock = clock

now = [0.0]
bucket = TokenBucket(10, 5.0, clock=lambda: now[0])
now[0] += 1.0   # advance one second
```

### Repo layout

```
coding-prep/
  templates/        Solution.java, solution.py
  systems/          rate_limiter/, lru_cache/, file_system/ ...
  concurrency/      blocking_queue/, rw_lock/, thread_pool/ ...
  serving/          batcher/, router/, load_shedder/ ...
  dsa/              heaps/, graphs/, intervals/ ...
  log.md            date, problem, time taken, bugs made, what to redo
```

### Shared-pad practice

- [ ] Ask the recruiter which tool the round uses and whether code can be executed in it.
- [ ] Open that tool's free practice sandbox once on day 1. Check which language version it runs and whether your template compiles there unchanged.
- [ ] From day 4, do every timed problem in the pad or a plain editor, talking aloud, with a 45-minute timer.
- [ ] Record two sessions and watch them: note silences, and every time you ran code before reading it.

## Problem bank

Twenty-six problems and eight algorithm topics in four groups, ordered by how likely each group is for this team. "Reported" means a candidate write-up named it for Netflix; the rest are my predictions from the role. For every problem, a solution only counts as done once the follow-ups are answered too.

### A. Practical systems problems (highest priority)

| Problem | Core idea | Follow-ups to prepare |
| --- | --- | --- |
| Rate limiter (reported) | Token bucket; also sliding-window log and sliding-window counter | Per-key limits, thread safety without one global lock, memory cleanup of idle keys, distributed version |
| LRU cache (reported) | Hash map plus doubly linked list | TTL expiry, thread safety, LFU variant, size by bytes not count |
| In-memory file system (reported) | Tree of nodes with a child map | `ls` ordering, path parsing errors, fine-grained locking, large files |
| Key-value store with transactions | Stack of change maps for begin, commit, rollback | Nested transactions, concurrent readers, snapshot reads |
| Time-based key-value store | Per-key sorted timestamps with binary search | Out-of-order writes, retention, memory bound |
| Hit counter / sliding-window metrics | Ring buffer of time buckets | Percentiles, many keys, concurrent increments |
| Top-K most watched in a time window | Bucketed counts plus a heap | Streaming updates, approximate counting at scale |
| Log parser and aggregator | Streaming parse, group, aggregate | Malformed lines, input larger than memory, out-of-order events |
| Delayed job scheduler | Min-heap by run time plus a worker loop | Cancellation, recurring jobs, shutdown, clock injection |
| Retry with backoff and circuit breaker | State machine: closed, open, half-open | Jitter, retry budgets, per-endpoint state |
| Consistent hash ring | Sorted ring with virtual nodes | Node add and remove, replication, load skew |

### B. Concurrency building blocks

| Problem | Core idea | Follow-ups to prepare |
| --- | --- | --- |
| Bounded blocking queue | Lock with two conditions: not-full, not-empty | Timeouts, close and drain, why `while` not `if` around `wait` |
| Read-write lock (reported) | Reader count plus writer flag | Writer starvation, reentrancy, fairness |
| Thread pool | Worker threads pulling from a blocking queue | Graceful shutdown, rejection policy, task exceptions |
| Thread-safe LRU | One lock first, then striping | Why striping breaks global LRU order, and what to trade |
| Concurrent counter per key | `ConcurrentHashMap` with `LongAdder`, or atomic compute | Hot keys, snapshot consistency |
| Single-flight cache loader | One in-flight future per key | Failure propagation, timeout, negative caching |
| Semaphore-based concurrency limiter | Permits with try-acquire and timeout | Adaptive limit from observed latency |
| Print in order / alternate threads | Condition variables or semaphores | Generalizing to N threads |

### C. Serving-domain problems (my predictions for this team)

| Problem | Core idea | Follow-ups to prepare |
| --- | --- | --- |
| Dynamic request batcher | Flush when batch is full or the oldest request has waited max delay | Per-request futures, deadlines, back-pressure, partial failure |
| Weighted A/B traffic router | Hash user ID into a cumulative weight table | Sticky assignment, changing weights with minimal reshuffle, rule validation |
| Priority load shedder | Admission by priority class against an in-flight limit | Starvation, deadline-aware dropping, per-tenant quotas |
| Model version registry | Versioned map with promote and rollback | Atomic switch under load, keeping the old version warm |
| Least-loaded replica picker | Power of two choices on in-flight counts | Stale load data, slow-start for new replicas |
| Deadline propagation wrapper | Carry remaining budget through nested calls | Cancellation, cleanup of abandoned work |
| Token stream merger | Merge several ordered streams with a heap | Back-pressure, slow producers, bounded buffers |

### D. Core data structures and algorithms

Medium difficulty, practical framing. One or two problems per topic is enough if you already know the pattern.

| Topic | Representative problems |
| --- | --- |
| Heaps | Merge K sorted lists (reported), K closest, running median |
| Hash maps and sliding window | Longest substring with K distinct, subarray sum equals K |
| Intervals | Merge intervals, meeting rooms, peak concurrent viewers |
| Graphs | Topological sort of service dependencies, cycle detection, shortest path in a grid |
| Trees and tries | Autocomplete with a trie, serialize a tree, directory tree printing |
| Binary search | Search on answer: minimum capacity to finish within a deadline |
| Design-flavored | Iterator over nested lists, LFU cache, snapshot array |
| Union-find | Group connected devices or accounts |

Skip hard dynamic programming and puzzle-style problems unless your recruiter says otherwise; the reports do not point there.

## Day-by-day plan

Seven days at about 3 hours a day, since I do not know your interview date. With less time, do days 1, 2, 3 and 7. With more, repeat days 4 to 6 with different problems from the bank. Log every problem in `log.md`: time taken, bugs made, what to redo.

### Day 1: setup, language choice, baseline

- [ ] Email the recruiter: date, length, tool, whether code runs, one problem or two, and whether the interviewer is from the team.
- [ ] Set up both environments and both templates (section above). Check the template in the interview tool's sandbox.
- [ ] Do the 20-minute language test: thread-safe LRU with TTL in Java, then in Python. Choose your language.
- [ ] Baseline: solve the rate limiter cold, timed at 45 minutes, talking aloud. Do not look anything up.
- [ ] Write down what slowed you: syntax, library calls, design, or testing. That list sets your emphasis for the week.

Done when: language chosen, templates run in the pad, baseline logged.

### Day 2: rate limiter and caches, in depth

- [ ] Rate limiter three ways: token bucket, sliding-window log, sliding-window counter. State the memory and accuracy trade-off of each in one sentence.
- [ ] Make it per-key and thread-safe. Start with one lock, then per-key locks, then lock-free with compare-and-set. Explain when each is worth it.
- [ ] Add idle-key cleanup and an injectable clock. Test bursts, refill and boundary times.
- [ ] LRU cache from memory with your own linked list, then with the library shortcut (`LinkedHashMap` or `OrderedDict`). Know both.
- [ ] Add TTL, then thread safety. Explain why lock striping breaks exact LRU order.
- [ ] Talk through the distributed versions aloud: central store with atomic operations, or local limiters with periodic sync.

Done when: you can write either from a blank file in 15 minutes with tests.

### Day 3: concurrency primitives

- [ ] Review the cheat sheet for your language (below). Write each primitive once from memory.
- [ ] Bounded blocking queue with lock and two conditions. Add timeouts and close.
- [ ] Read-write lock. Then fix writer starvation.
- [ ] Thread pool on top of your blocking queue, with graceful shutdown and task-exception handling.
- [ ] Single-flight cache loader: concurrent callers for one key trigger one load.
- [ ] For each: write a test with the concurrent harness that would fail if the lock were removed.
- [ ] Say aloud the definitions you may be asked: race condition, deadlock and its four conditions, visibility vs atomicity, and what `volatile` does and does not give you (Java) or what the GIL does and does not protect (Python).

Done when: blocking queue and read-write lock each take under 15 minutes.

### Day 4: stateful systems problems, timed

Two 45-minute sessions in the pad, completion off, talking aloud. Ten minutes of review after each.

- [ ] Session 1: in-memory file system, including `ls`, error cases, then the locking discussion.
- [ ] Session 2: key-value store with nested transactions.
- [ ] Untimed afterward: time-based key-value store and delayed job scheduler.
- [ ] For each, write the three follow-up questions you would ask as the interviewer, and answer them.

Done when: both sessions finish with working tests inside 45 minutes.

### Day 5: serving-domain problems

- [ ] Dynamic batcher: flush on size or max wait; return a future per request. This is the closest problem to the team's real work, so do it twice.
- [ ] Weighted A/B router with sticky assignment by user hash. Then change weights and measure how many users moved.
- [ ] Priority load shedder with an in-flight limit.
- [ ] Least-loaded replica picker using two random choices.
- [ ] For each, prepare the "at scale" extension in three sentences, using what you built for the manager round.

Done when: the batcher works under the concurrent harness with deadlines.

### Day 6: algorithms and a full mock

- [ ] Ninety minutes, 20 minutes per problem: merge K sorted lists, top-K in a window, merge intervals, topological sort, trie autocomplete.
- [ ] For each, state time and space complexity before coding, and name the edge cases first.
- [ ] Full mock, 60 minutes, with a peer or recorded: one problem you have not practised from group A or C, with the peer adding a requirement at minute 25 and asking for thread safety at minute 40.
- [ ] Review the recording against the checklist in the next section.

Done when: mock reviewed and your two weakest habits written down.

### Day 7: consolidate

- [ ] Redo the two problems with the worst entries in `log.md`.
- [ ] One more 45-minute timed problem, new to you.
- [ ] Rewrite the cheat sheet from memory, then compare.
- [ ] Prepare your opening two minutes: the clarifying questions you always ask.
- [ ] Test the pad, camera and microphone. Stop early.

## Running the 60 minutes

At L5 and L6 the interviewer is grading judgment as much as code: how you scope, what you choose not to build, and how the design holds up when requirements change. A time budget that works:

| Minutes | What you do | What the interviewer sees |
| --- | --- | --- |
| 0 to 5 | Clarify: inputs, scale, single or multi-threaded, error behavior, what "done" means | You do not code against an assumed spec |
| 5 to 10 | State the approach, the data structures and the complexity. Propose the interface. Get agreement. | Design before typing |
| 10 to 30 | Write the simplest correct version. Narrate decisions, not keystrokes. | Clean, readable code at a steady pace |
| 30 to 37 | Test: normal case, boundaries, empty input, failure path. Run it if the pad allows; otherwise trace by hand. | You verify your own work unprompted |
| 37 to 55 | Follow-ups: new requirement, thread safety, scale | The design absorbs change without a rewrite |
| 55 to 60 | Say what you would do with another hour, then your questions | Awareness of what is unfinished |

Habits that separate senior from mid-level in this round:

- **Design the interface for the follow-up you can predict.** Per-key state, an injected clock and a small strategy interface cost two minutes and make the second half easy.
- **Start with one lock and say so.** "A single lock is correct; here is where it would contend and what I would do then" beats a premature lock-free attempt with a bug.
- **Name the trade-off every time you choose.** Memory vs accuracy, simplicity vs throughput, exact vs approximate.
- **Handle errors deliberately.** Invalid arguments, capacity zero, missing keys. Decide between exception and return value and say why.
- **Keep names and structure reviewable.** Small methods, no single-letter names outside loops, constants named.
- **Write tests before being asked.** Three or four cases, including one that exercises time or concurrency.
- **When stuck, say what you are considering.** Silence is the worst signal; a wrong idea examined aloud is fine.
- **Take hints at once.** Acknowledge, adjust, continue. Defending a weak approach costs more than the approach.

The distributed follow-up usually needs no code. Have a 90-second answer per problem: where state lives, what is atomic, what happens on a node failure, and what accuracy you give up.

## Cheat sheets

The library calls these problems need, side by side. You should be able to write every cell in your chosen language from memory by day 3.

| Need | Java | Python |
| --- | --- | --- |
| Map with default | `map.computeIfAbsent(k, x -> new ArrayList<>())`, `map.merge(k, 1, Integer::sum)` | `defaultdict(list)`, `Counter` |
| Sorted map | `TreeMap`: `floorKey`, `ceilingKey`, `headMap` | No built-in; sorted list with `bisect` |
| Min-heap | `PriorityQueue<>(comparator)` | `heapq.heappush`, `heappop` on a list |
| Double-ended queue | `ArrayDeque` | `collections.deque` |
| LRU shortcut | `LinkedHashMap(cap, 0.75f, true)` with `removeEldestEntry` | `OrderedDict.move_to_end`, `popitem(last=False)` |
| Sort by key | `list.sort(Comparator.comparing(X::field))` | `sorted(xs, key=lambda x: x.field)` |
| Mutex | `ReentrantLock` with `lock()` and `unlock()` in `finally`; or `synchronized` | `threading.Lock` used with `with` |
| Condition variable | `lock.newCondition()`, `await()`, `signalAll()` | `threading.Condition`, `wait()`, `notify_all()` |
| Read-write lock | `ReentrantReadWriteLock` | Not in the standard library; build it |
| Atomic counter | `AtomicLong`, `LongAdder`, `compareAndSet` | None; guard with a `Lock` |
| Concurrent map | `ConcurrentHashMap.compute` is atomic per key | `dict` plus a `Lock` for compound operations |
| Thread pool and futures | `Executors.newFixedThreadPool`, `CompletableFuture` | `concurrent.futures.ThreadPoolExecutor`, `Future` |
| Semaphore | `Semaphore.tryAcquire(timeout, unit)` | `threading.Semaphore.acquire(timeout=...)` |
| Blocking queue | `ArrayBlockingQueue`, `LinkedBlockingQueue` | `queue.Queue(maxsize)` |
| Start gate, completion signal | `CountDownLatch` | `threading.Event`, `threading.Barrier` |
| Monotonic time | `System.nanoTime()` | `time.monotonic()` |

Mistakes that cost people the round:

| Java | Python |
| --- | --- |
| Comparing `Integer` objects with `==` instead of `equals` | Assuming the GIL makes `x += 1` or check-then-set safe; it does not |
| `int` overflow in time or counter arithmetic; use `long` | `heapq` comparing the second tuple element on ties; add a counter as tie-breaker |
| Check-then-act on a `ConcurrentHashMap` with separate `get` and `put` | Mutable default arguments such as `def f(x, cache={})` |
| Forgetting `unlock()` in `finally` | Using `time.time()` for durations; it can jump |
| `if` instead of `while` around `await()` | `if` instead of `while` around `wait()` |
| Iterating a `PriorityQueue` and expecting sorted order | Deep recursion hitting the recursion limit; use an explicit stack |
| Using `HashMap` from several threads | Sharing a `deque` or `dict` across threads for compound updates without a lock |

Concurrency ideas to explain in two sentences each: mutual exclusion vs visibility, deadlock and lock ordering, starvation and fairness, spurious wakeups, lock striping, compare-and-set and retry loops, and why a single lock is often the right first answer.

## Sources

All are third-party candidate reports or guides, not Netflix statements. Format varies by team; your recruiter's answer outranks them.

- [interviewing.io guide to Netflix's process](https://interviewing.io/netflix-interview-questions): round length, two-part questions, team variation, language deep dives.
- [Design Gurus on Netflix interviews](https://designgurus.substack.com/p/netflix-system-design-interview-how): 60-minute screen, shared pad, practical problems, pull-request standard.
- [2026 loop write-up on dev.to](https://dev.to/interviewshow-cs/netflix-sde-interview-experience-2026-full-interview-loop-breakdown-core-coding-questions-17mc): rate limiter, LRU cache, merge K lists, in-memory file system, and their follow-ups.
- Glassdoor and other candidate reports of a read-write lock and thread-safe rate limiter questions: read as search excerpts only.
- The serving-domain problems in group C and the day plan are my own predictions and recommendations.
