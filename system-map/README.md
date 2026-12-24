# A working map of a business

**For:** anyone who has to understand, explain or change a system with a lot of moving parts.

[![Animation: a guided walk through a 3D model of a made-up pet food business](walkthrough.webp)](https://bvanorsdel.github.io/ai-operations-playbook/system-map/index.html)

This is a similar example to a map we made with this dark software factory. The real one can't be public, so this business is made up. Thistle & Paw cooks meals to order for dogs with allergies. It has 85 parts and 138 connections, about the size and shape of a real product.

## The problem

I decide what gets built, and I don't read code. To decide well I need to know which part does what, what comes before it, and who notices when it stops.

A flat diagram struggles with this many parts. It ends up too small to read or too simple to be true.

## What I decided, and why

- **Draw it as a building.** People are at the top and records are in the basement, so an order travels down through the floors.
- **Put other companies outside the walls.** We don't control them, and the picture should say so.
- **Draw two kinds of line.** A solid line waits for an answer. A dashed line is a signal, and the sender moves on. Confusing the two is an easy way to break something.
- **Tell one order's story.** A list of parts doesn't explain a system. Following something through it does.
- **Show it going wrong too.** The second walk follows a bad batch: who is told, what stops by itself, and what waits for a person.
- **Say what's switched off.** A part that was built and turned off is drawn as an outline.

## Try it

**[Open the map](https://bvanorsdel.github.io/ai-operations-playbook/system-map/index.html).** It works on a phone too. You can also download this repo and open `system-map/index.html`. Either way it needs an internet connection the first time, to load the 3D library ([three.js](https://threejs.org)). Nothing you do in it is sent anywhere.

Choose **Follow one order**, then use the arrow keys.

## Make one of your own

Everything on the map is in [`map-data.js`](map-data.js), as plain text: the floors, the parts, the connections and the walks. Ask your AI assistant to replace it with your business, then check its work:

```
python -m unittest discover -s system-map/tests
```

Keep the seven floors, because the page has a shape and a color for each. You can rename them. The tests fail if a connection or a step names a part that doesn't exist, or if a part isn't connected to anything. They can't tell you whether the map is true. For the real one, a script also compares the map with the code and lists anything that's in one and not the other.

## What I'd do differently

I'd make the map sooner. The project was almost a year old before I asked for one.

I'd also decide on day one how it stays true. A map goes out of date with every change, and one that's wrong is worse than none. The script that compares the real map with the code is what makes it worth keeping.
