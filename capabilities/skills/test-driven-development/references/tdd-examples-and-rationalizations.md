# TDD Examples, Diagram, Red Flags & Rationalizations (`cap-test-driven-development`)

## Red-Green-Refactor Cycle Diagram

```dot
digraph tdd_cycle {
    rankdir=LR;
    red [label="RED\nWrite failing test", shape=box, style=filled, fillcolor="#ffcccc"];
    verify_red [label="Verify fails\ncorrectly", shape=diamond];
    green [label="GREEN\nMinimal code", shape=box, style=filled, fillcolor="#ccffcc"];
    verify_green [label="Verify passes\nAll green", shape=diamond];
    refactor [label="REFACTOR\nClean up", shape=box, style=filled, fillcolor="#ccccff"];
    next [label="Next", shape=ellipse];

    red -> verify_red;
    verify_red -> green [label="yes"];
    verify_red -> red [label="wrong\nfailure"];
    green -> verify_green;
    verify_green -> refactor [label="yes"];
    verify_green -> green [label="no"];
    refactor -> verify_green [label="stay\ngreen"];
    verify_green -> next;
    next -> red;
}
```

## RED & GREEN Code Examples

### RED — Write One Minimal Failing Test

**Good (clear name, tests real behavior, one thing):**
```typescript
test('retries failed operations 3 times', async () => {
  let attempts = 0;
  const operation = () => {
    attempts++;
    if (attempts < 3) throw new Error('fail');
    return 'success';
  };

  const result = await retryOperation(operation);

  expect(result).toBe('success');
  expect(attempts).toBe(3);
});
```

**Bad (vague name, tests mock instead of real code):**
```typescript
test('retry works', async () => {
  const mock = jest.fn()
    .mockRejectedValueOnce(new Error())
    .mockRejectedValueOnce(new Error())
    .mockResolvedValueOnce('success');
  await retryOperation(mock);
  expect(mock).toHaveBeenCalledTimes(3);
});
```

### GREEN — Write Minimal Code (No YAGNI Over-Engineering)

**Good (just enough to pass):**
```typescript
async function retryOperation<T>(fn: () => Promise<T>): Promise<T> {
  for (let i = 0; i < 3; i++) {
    try {
      return await fn();
    } catch (e) {
      if (i === 2) throw e;
    }
  }
  throw new Error('unreachable');
}
```

**Bad:** Adding unrequested `maxRetries`, `backoff`, `onRetry` options before any test requires them.

### Bug-Fix Walkthrough (Empty Email Accepted)

1. **RED:** `test('rejects empty email', async () => { expect((await submitForm({ email: '' })).error).toBe('Email required'); });`
2. **Verify RED:** Run test command → `FAIL: expected 'Email required', got undefined`.
3. **GREEN:** `if (!data.email?.trim()) return { error: 'Email required' };`
4. **Verify GREEN:** Run test suite → `PASS`.
5. **REFACTOR:** Extract shared field validation only if needed while keeping suite green.

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "Too simple to test" | Simple code breaks. Test takes 30 seconds. |
| "I'll test after" | Tests written after pass immediately — which proves nothing. You never watched it fail, so you never proved it catches the bug. |
| "Tests after achieve same goals (spirit not ritual)" | Tests-after answer "what does this do?"; tests-first answer "what should this do?" Tests-after are biased by code already written. |
| "Already manually tested" | Manual testing is ad-hoc, unrecorded, and non-repeatable across future edits. |
| "Deleting X hours is wasteful" | Sunk cost fallacy. Keeping untrusted code and bolting tests on later wastes more time in debugging. |
| "Keep as reference, write tests first" | You'll adapt it — that's testing after. Delete means delete. |
| "Need to explore first" | Fine. Throw away exploration, start fresh with TDD. |
| "Test hard = design unclear" | Listen to the test. Hard to test = hard to use. Simplify the interface. |
| "TDD will slow me down" | TDD prevents production debugging and regression rework — faster, not slower. |
| "Existing code has no tests" | You're improving it. Add characterization/regression tests first. |

## Red Flags — STOP and Start Over

- Code before test, test after implementation, or test passes immediately
- Can't explain why the test failed, or tests deferred to "later"
- Rationalizing "just this once", "already manually tested", "spirit not ritual", "keep as reference", or "already spent X hours"

**All of these mean: Delete the unverified production code and start over with TDD.**

## When Stuck

| Problem | Solution |
|---------|----------|
| Don't know how to test | Write wished-for API and assertion first. Ask your human partner. |
| Test too complicated | Design too complicated — simplify the interface. |
| Must mock everything | Code too coupled — use dependency injection. |
| Test setup huge | Extract helpers; if still complex, simplify design. |
