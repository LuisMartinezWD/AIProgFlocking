# Boids Flocking Simulation

This project implements a real-time 2D flocking simulation in Python using `pygame`. Each boid follows three simple local rules:

- **Separation**: avoid crowding nearby boids
- **Alignment**: match the average heading of nearby boids
- **Cohesion**: steer toward the local center of mass

Despite the simple rules, the flock exhibits emergent group motion.

## Features

- 45 boids by default, with command-line configuration for flock size
- Neighbor detection with separate radii for flocking and separation
- Speed and steering-force limits for stable movement
- Screen wrapping so boids remain on screen continuously
- Triangle-shaped boids that point in the direction of travel
- Optional mouse target: left click to create a target, right click to clear it

## Requirements

- Python 3.10+
- `pygame`

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the simulation

```bash
python boids.py
```

## Example configuration

```bash
python boids.py --boids 60 --neighbor-radius 80 --separation-radius 28 --separation-weight 2.0 --alignment-weight 1.1 --cohesion-weight 0.9
```

## Controls

- **Close window**: quit simulation
- **Left click**: place a temporary target for the flock to seek
- **Right click**: clear the target

## Assignment coverage

This implementation satisfies the assignment requirements by including:

- boid position, velocity, and acceleration
- `update()`, `draw()`, and `flock()` behavior
- neighbor detection within a fixed radius
- separation, alignment, and cohesion rules
- speed and force limiting
- real-time visualization with directional triangles
- configurable parameters for experimentation

## Reflection questions

**Which of the three rules had the biggest effect on visible flock behavior?**  
Alignment usually has the biggest visible effect because it quickly makes nearby boids point and travel in the same direction. Once headings match, the flock starts to look coordinated instead of random.

**What happens if separation is too strong?**  
If separation is too strong, boids spend most of their time pushing away from each other instead of grouping up. The flock breaks apart into scattered individuals or jittery clusters that never fully settle.

**What happens if cohesion is too strong?**  
If cohesion is too strong, boids rush too aggressively toward the local center and bunch up unnaturally. That often creates dense clumps, overshooting, or unstable swirling unless separation is also increased.

**Why does flocking count as emergent behavior?**  
Flocking is emergent because no single boid is in charge and no global formation is programmed directly. The large-scale group motion appears automatically from many boids following the same simple local rules.

**What is the time complexity of checking every boid against every other boid?**  
A naive all-pairs neighbor check is \(O(n^2)\) because each boid compares itself with every other boid. As the number of agents grows, the amount of work rises quadratically.

**How could you optimize this for hundreds or thousands of agents?**  
A common optimization is spatial partitioning, such as a uniform grid, quadtree, or spatial hash, so each boid only checks nearby cells instead of the whole flock. This reduces unnecessary distance checks and scales much better for large simulations.

## Ideas for extension

- obstacle avoidance
- predator/prey behavior
- color-coded sub-flocks
- spatial partitioning for performance
- wall avoidance instead of wrapping
