---
layout: default
title: Task Lifecycle and Switching
parent: Reference Guide
nav_order: 3.92
has_toc: true
nav_exclude: true
---

# Task Lifecycle and Switching

* TOC
{:toc}

This page describes how a task is registered, selected, activated, run, and deactivated, and what `fourier-grx` actually does during a task switch. It is based on **v4.4.98**.

## 1. Three layers

| Layer | Object | Role |
|-------|--------|------|
| Command | `TaskMenuM4L` / `TaskMenuRobotReal` / `TaskMenuGRX` | TIDs such as 4020, 4129, 4210; shared tasks (e.g. 1, 34–36, 960) come from `TaskMenuRobotBase` / `TaskMenuRobotReal` / `TaskMenuGRX` |
| Management | `FSMManager` / `FSMItem` | Registered tasks, pending TID, current TID, modules |
| Implementation | `TaskBase` subclass / algorithm model | Computes joint targets and handles protection |

A task is not just a function:

```text
Task class
  ├─ task_key       : public TID
  ├─ task_model     : algorithm model / state machine
  ├─ task_component : composable sub-tasks
  ├─ on_activate    : once when entering
  ├─ on_deactivate  : once when leaving
  ├─ on_enter       : every control cycle
  ├─ on_tick        : every control cycle (main logic)
  └─ on_exit        : every control cycle
```

## 2. Registration

```python
@TaskRegistry.register(RobotName.M4LT1, RobotName.M4LT2)
class TaskM4LForwardWalk(TaskM4LBase):
    ...
```

At robot initialization:

```text
RobotM4LT1._init_task()
  → TaskRegistry.get_tasks(RobotName.M4LT1)
  → _register_task(task_cls)
  → TaskBase.add_task(task_type)
  → FSMManager.add_task(...)
  → FSMItem inserted into FSMManager.tasks
```

Therefore:

- a TID in an enum does not guarantee registration for the current model;
- the same TID may map to different implementations on different models;
- an unregistered TID is ignored and logged: `set_task_command` returns `FunctionResult.FAIL`, and an unregistered TID written through `task/client` logs `Task command value ... is not supported.`.

## 3. Hook semantics

| Hook | When | Typical use |
|------|------|-------------|
| `on_activate` | Once when switching into the task | Initialize model, cache posture, set initial control mode |
| `on_deactivate` | Once when switching out | Clear feedforward, restore PID, reset reported fields |
| `on_enter` | **Every control cycle** | Read inputs, prepare this cycle |
| `on_tick` | **Every control cycle** | Advance trajectory / algorithm / state machine |
| `on_exit` | **Every control cycle** | Finalize, publish state, handle finish |

`on_enter` / `on_tick` / `on_exit` are per-cycle phases, not one-time enter/exit hooks. Use `on_activate` / `on_deactivate` for one-time work.

## 4. Switch sequence

```text
client / gamepad / keyboard
        │ set_task_command(B)
        ▼
flag_task_command_update = SET
        │ next control cycle: update()
┌─────────────────────────────────────────────────────┐
│ 1. Read gamepad / keyboard input                     │
│ 2. Apply external task_command if present            │
│ 3. Check task B availability                         │
│    └─ unavailable: clear flag, keep task A           │
│ 4. Process command                                   │
│    ├─ clear update flag                              │
│    ├─ A != B → STAGE_INIT                            │
│    ├─ clear components                               │
│    ├─ register B components                          │
│    └─ task_execute = B                               │
└─────────────────────────────────────────────────────┘
        │ same cycle: execute()
┌─────────────────────────────────────────────────────┐
│ 5. task_executed(A) != task_execute(B)               │
│    ├─ A.on_deactivate()                              │
│    └─ B.on_activate()                                │
│ 6. B.on_enter()                                      │
│ 7. B.on_tick()                                       │
│ 8. B.on_exit()                                       │
│ 9. task_executed = B                                 │
└─────────────────────────────────────────────────────┘
```

Key points:

- switching and execution happen in the same control cycle;
- old `on_deactivate` runs before new `on_activate`;
- new `on_enter` / `on_tick` / `on_exit` run in the activation cycle;
- unavailable tasks are not switched to; the update flag is cleared;
- task switching clears the component table.

## 5. Different TID vs same TID

| Case | Stage | Meaning |
|------|-------|---------|
| First start (no executed task → B) | `STAGE_INIT` | First entry into the task; full initialization |
| A → B | `STAGE_INIT` | Entering from another task; full initialization |
| A → A | `STAGE_START` | Re-triggering the same task; usually restart / replay |

First start and A → B both enter `STAGE_INIT`. Re-sending the current TID does not call `on_activate` again, but it resets the task model stage to `STAGE_START` (component stages are not reset). Some tasks (for example assist PD) require this model-stage reset to apply changed parameters again; `on_activate` is not re-run.

## 6. Tasks and modules

A module (component) is a sub-task inside a task:

```text
Task B
  ├─ component 1
  ├─ component 2
  └─ component 3 ...
```

- switching tasks clears `components`;
- the new task's `task_component` list is registered recursively;
- component objects are task objects too and can keep their own stage; the composite task invokes component logic, while the FSM executes only the current task;
- gamepad `R1` selects a module, `R2` double-click confirms;
- MID values are model- and version-dependent.

## 7. Task types

| Type | Meaning | Behavior |
|------|---------|----------|
| `IDLE` | Idle | No motion output |
| `NORMAL` | Normal cyclic task | Runs continuously; `flag_task_running` is set |
| `ONESHOT` | One-shot task | Task switches itself when finished |

> Note: the `task_type` parameter of `TaskBase.add_task` is the task function type
> `TaskFunctionType` (`STANDALONE` / `COMPONENT` / `META`, ...), not the FSM `TaskType`
> listed above. `TaskBase.add_task` registers a task whose `task_key` is
> `TaskMenuRobotBase.TASK_IDLE` as `TaskType.IDLE`, and all other existing tasks as
> `TaskType.NORMAL`. No task registration path currently uses `TaskType.ONESHOT`; that
> value is reserved.

Function types:

| Type | Meaning |
|------|---------|
| `STANDALONE` | Independent task; may use all joints |
| `COMPONENT` | Controls only associated joints; usually combined |
| `META` | Advances a model / planner; may not drive joints directly |

## 8. Safety overrides

Task commands are not the highest priority. Safety logic acts in two stages:

- State update and command update (`control_loop_update_state` / `control_loop_update_command`): checks host heartbeat timeout and `flag_emergent_stop` (set by the hardware e-stop or actuator communication timeout) before gamepad/keyboard input and external task commands.
- After the algorithm stage (`control_loop_protection`): checks actuator errors, joint overload, velocity protection, and position protection; a trigger queues a task switch that takes effect on the next control cycle. Task-level torque protection is checked inside the task's `_function_meta`; after 0.1 s of continuous excess it switches back to `TASK_IDLE`.

| Condition | Behavior |
|-----------|----------|
| Heartbeat timeout | Standard models switch to `TASK_SERVO_OFF`; M4LT2 switches to high damping |
| Hardware e-stop / all actuators timing out for ≥ 1.0 s | Sets `flag_emergent_stop`; M4LT1 / P1 switch to `TASK_SERVO_OFF`, M4LT2 enters high-damping braking |
| Actuator error | Sets `flag_error` and switches to `TASK_IDLE` |
| Actuator communication timeout (0.2 s per actuator) | Sets `flag_emergent_stop`; M4LT2 switches to high damping, M4LT1 / P1 switch to `TASK_SERVO_OFF`; a partial timeout latches `flag_robot_actuator_timeout` and keeps protection active until cleared |
| Joint overload (measured torque above `joint_protect_effort` for 0.1 s continuously) | Sets `flag_robot_over_load` and switches to `TASK_SERVO_OFF` |
| Task-level torque protection (0.1 s continuously above the task limit) | Sets `flag_robot_torque_protection`, pauses the task and switches back to `TASK_IDLE`; latched until explicitly cleared |
| Velocity / position protection | Switch to `TASK_SERVO_OFF`; flags latch until cleared |

A newly sent task can therefore be overridden by safety logic. When diagnosing “task did not run,” check `flag_emergent_stop`, `flag_host_heartbeat_timeout`, `flag_robot_error`, `flag_robot_over_load`, `flag_robot_torque_protection`, and protection flags first.

## 9. Gamepad behavior

| Action | Actual behavior |
|--------|-----------------|
| `L1` | Single click cycles task selection |
| `L2` | **Double-click within 0.3 s** confirms task |
| `R1` | Single click cycles module selection |
| `R2` | **Double-click within 0.3 s** confirms module |
| `Share` | Reverse task selection direction |
| `Option` | Reverse module selection direction |

Shortcut buttons (for example `logo` servo-off, `square` stand, `triangle` passive walk) also require a double-click. Button names depend on the gamepad type; confirm the selected task in the terminal output.

## 10. Minimal custom task structure

```python
from fourier_grx.task import TaskBase
from fourier_grx.task.fi_task_registry import TaskRegistry
from fourier_grx.predefine import RobotName, TaskFunctionType
from fourier_core.predefine import FunctionResult

@TaskRegistry.register(RobotName.M4LT1)
class MyTask(TaskBase):
    def __init__(self, fsm_manager):
        super().__init__(
            fsm_manager=fsm_manager,
            task_type=TaskFunctionType.STANDALONE,
        )

    def register(self, fsm_manager):
        super().register(fsm_manager=fsm_manager)
        self.task_key = MyTaskMenu.MY_TASK
        return FunctionResult.SUCCESS

    def function_on_activate(self, **kwargs):
        return FunctionResult.SUCCESS

    def function_standalone(self, **kwargs):
        return FunctionResult.SUCCESS
```

`task_key` must be set in `register()`; setting it after `super().__init__()` in `__init__` is too late—`add_task()` has already run and the task is registered under the base-class default `TASK_IDLE`.

A real task also needs a TID, registration for the target model, cleanup in `on_deactivate`, explicit safety boundaries, and simulator / no-load validation.

## 11. Common issues

### Command sent but task did not switch

Check registration, `available`, heartbeat / e-stop / protection overrides, and the startup mode and initial task state: `mode: debug` sets the task to `TASK_IDLE` after startup, while `mode: release` enters the `ready_state` flow; the run mode itself does not filter tasks.

### Parameter changed but has no effect

Some parameters are read every cycle, some only at `STAGE_INIT` / `STAGE_START`, and some require trajectory regeneration. Follow the specific task page.

### Modules disappeared after switching

Expected. The component table is cleared on task switch and rebuilt for the new task. Do not keep component references across tasks.

### Why is `on_enter` called so often?

It runs every control cycle. Put one-time logic in `on_activate`.

## Related pages

- [Runtime Architecture](/fourier-grx-M4/docs/en/reference/runtime_architecture)
- [Task Description](/fourier-grx-M4/docs/en/tasks)
- [User API](/fourier-grx-M4/docs/en/reference/user)
- [Run Modes](/fourier-grx-M4/docs/en/reference/run_type)
- [Velocity and Position Protection](/fourier-grx-M4/docs/en/reference/protection)
