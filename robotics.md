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

## Evaluation and limitations
The pilot focused on a small set of red and blue blocks in a tabletop setup. The evaluation tracked whether the task succeeded, how far the endpoint was from the target and how long execution took. Physical execution showed that the stages could work together in the tested setup; it does not establish generalisation to unfamiliar objects, lighting or clutter. A next experiment would hold out entire scenes, vary lighting and distinguish object-selection errors from errors during motion.

This case study does not include lab code, recordings, raw data or unpublished performance figures.
