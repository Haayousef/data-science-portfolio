# Language-guided robot manipulation

**MSc Data Science dissertation · University of Surrey**

## The problem
A language instruction can identify the task, but a robot still needs a reliable way to locate the object and produce a motion. My dissertation brought those stages together for tabletop grasping and pushing. The integrated system was tested on a physical Franka Emika Panda.

## My contribution
I connected the perception and motion systems using Python and ROS. The perception stage turned a camera image and instruction into an object mask. I used the RGB image and mask as an explicit handoff to the learning-from-demonstration pipeline, which generated a trajectory based on recorded demonstrations. Keeping the handoff visible let me separate perception failures from motion failures during integration.

```mermaid
flowchart LR
    A[Instruction and RGB image] --> B[Vision-language perception]
    B --> C[RGB and object mask]
    C --> D[Motion learned from demonstrations]
    D --> E[Franka Panda execution]
```

## What I debugged
When moving to the Franka, I encountered a mismatch between the coordinate frames used by the two parts of the system. I standardised the base-frame convention and used static transforms where needed. I kept the motion-planning checks separate from the Cartesian execution path so it was clear what was running on the robot.

## Engineering decisions

| Decision | Why it mattered | What the evidence supports |
| --- | --- | --- |
| Use the RGB image and segmented object mask as the interface between stages | The input to learned motion can be inspected independently of the instruction parser | A visible handoff helps separate object-selection faults from motion faults. It does not prove either stage is independently robust. |
| Standardise the robot base frame when moving to the Franka | The same point can be expressed differently in the camera and robot frames | Frame alignment was an integration issue, not evidence that retraining the perception model was necessary. |
| Keep the physical trial separate from planning checks | Planning and execution answer different questions | A successful plan is not a successful manipulation; verify the physical endpoint and task outcome. |

## Evaluation and limitations
The pilot focused on a small set of red and blue blocks in a tabletop setup. The evaluation tracked whether the task succeeded, how far the endpoint was from the target and how long execution took. Physical execution showed that the stages could work together in the tested setup; it does not establish generalisation to unfamiliar objects, lighting or clutter. A next experiment would hold out entire scenes, vary lighting and distinguish object-selection errors from errors during motion.

I would evaluate the handoff and the outcome separately: first check that the selected mask covers the instructed object, then assess trajectory execution and the final task outcome. For a failure review, that distinction is more useful than a single success number.

This case study does not include lab code, recordings, raw data or unpublished performance figures.
