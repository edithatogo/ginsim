# Public workflow maintenance

This work contributes to [issue 25](https://github.com/edithatogo/ginsim/issues/25).
It changes only how the existing read-only conflict check starts.

- [~] Replace the failing direct PR trigger and wildcard with completion of
  `CI`. Retain default-branch pushes, the schedule and manual runs. Check
  permissions and both pins against the reviewed central workflow.
- [ ] Verify the proposed commit in Actions, then check a default-branch
  run and a named CI completion after integration. Keep the model, evidence
  registers, release controls and the independent privacy check unchanged.
