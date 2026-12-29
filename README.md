<img src="docs/front.jpg" alt="The brick house at night in the snow: every window lit and framed in small lights, more lights in the bushes, a wreath on the white front door" width="100%">

# The house is yours tonight

It is Christmas Eve, 1989. Everybody is still at the neighbors', and the front door is open.

This is a big warm brick house, and you walk through it. The tree is lit, the fire is going, the cookies next to the tree are still warm. There are two floors, an attic and a basement, and nobody to tell you to stop jumping on the sofa.

It runs in Godot 4.7. Nothing is waiting to be won here. You look around, you open doors, and sooner or later you find the television.

**An unofficial, non-commercial fan tribute** to the house in *Home Alone*. It is not connected with or endorsed by the makers of the film. No names, characters, pictures, music or footage from the film are in it.

## Come in

<img src="docs/hall.jpg" alt="The front hall: a staircase with a red runner and a garland on the banister, red and green leaf wallpaper, a row of small paintings going up, a green telephone on a side table" width="100%">

The stairs start right behind the front door. Go left for the living room, where a train runs around the tree.

<p>
<img src="docs/living.jpg" alt="The living room in lamplight, with nutcrackers on a table, the lit Christmas tree and the fireplace behind it" width="49.5%">
<img src="docs/fire.jpg" alt="Seven stockings over a burning fire, a skating scene above the mantel, the tree and the rails of a toy train beside it" width="49.5%">
</p>

The dining table waits for everybody. The attic keeps what nobody wanted to throw away.

<p>
<img src="docs/dining.jpg" alt="The dining room: deep red walls, a long table with candles and a big patterned rug under a chandelier" width="49.5%">
<img src="docs/attic.jpg" alt="The attic under a low wooden roof: furniture under white sheets, a rocking horse, an old film projector" width="49.5%">
</p>

The basement is less friendly. The furnace glows, and it has arms.

<img src="docs/basement.jpg" alt="The basement: crumbling walls, one bare bulb and a black furnace, glowing red, with thick pipes reaching out like arms" width="100%">

And out in the back yard, up in a tree, somebody left a light on.

<img src="docs/treehouse.jpg" alt="The tree house at night, on stilts around a bare tree in blue snow, with one warm lamp" width="100%">

## What there is to do

- **Ride the zip line.** It leaves from the attic window and ends at the tree house. A rope ladder takes you back down.
- **Slide down the laundry chute,** from upstairs straight to the basement.
- **Throw the switch by the front door** and the Christmas lights outside go dark. Throw it again.
- **Eat the cookies.** Somebody will be cross.
- Wind up the music box, play the piano one note at a time, pick up the telephone. There is a dial tone. For now.

### Two whole games are hidden inside

<p>
<img src="docs/tv.jpg" alt="Title screen of Bim and the Big Hush: a small golden bell with a face stands in a snowy toy village under a clock tower" width="49.5%">
<img src="docs/computer.jpg" alt="Low Water, seen on a curved old monitor: a brick pumping hall in coarse orange and teal pixels, with signs over dark doorways" width="49.5%">
</p>

**Bim and the Big Hush** is on the TV in the den. Bim is a small bell, the village has gone silent, and three levels stand between him and the clock tower. It jumps, it chimes, it is cheerful.

**Low Water** is on the old computer in the basement. You are alone in the Tallow Street pumping station with a lamp. Shut the sluices. Watch the water, because you are not quite alone. When you have finished it, go back upstairs and look at the telephone.

Both remember where you left off when you get up.

## Finding your way

| In the house | Keyboard and mouse | Controller |
|---|---|---|
| Walk | WASD or arrows | left stick |
| Look | mouse | right stick |
| Use a door, a switch, a screen | E | X |
| Jump, onto a bed or a box too | Space | A |
| Crouch, and crawl under a table | hold Ctrl or C | B, or press the right stick |
| Run | Shift | LB, or press the left stick |
| Menu | Esc | Start |
| Full screen | F11 | |

Wedged behind an armchair? The menu has an **I'm stuck** button. It can also take you back to the front door.

| In the games | Bim and the Big Hush | Low Water |
|---|---|---|
| Move and look | WASD and mouse | WASD and mouse |
| Space | jump, again in the air for a second jump | |
| E | chime | use |
| F | | lamp |
| Shift | | walk softly |
| Pause | P | Tab |
| Back to the house | Esc | Esc |

## Getting it to run

It was made and tested on Windows only. You need:

- [Godot 4.7, the .NET version](https://godotengine.org/download)
- the [.NET 10 SDK](https://dotnet.microsoft.com/download)
- [PowerShell 7](https://learn.microsoft.com/powershell/scripting/install/installing-powershell-on-windows)
- [Git LFS](https://git-lfs.com), because the house itself is two models of over 100 MB each

```
git lfs install
git clone https://github.com/chrisdfennell/HomeAloneHouse3D.git
```

Then double-click `Play.cmd`.

Use `git clone`, not the ZIP button. The download is about 1.4 GB, and the folder grows to about 6 GB once Godot has prepared everything. That happens on the first start only and took 11 minutes on our PC. After that the door opens quickly.

If Godot is not found, set the environment variable `GODOT` to its `.exe`.

## How it is built

Nobody pushed these walls around by hand. The house is a list of numbers in [`blender/plan.py`](blender/plan.py): walls, doors, windows, stairs, in meters. Python scripts read it in Blender and put up the brick, the trim, the roof and most of the furniture. Blender then works out how the lamplight falls in the hall, the landing and the living room, and saves it with the house. C# in Godot does the rest.

| Folder | What is in it |
|---|---|
| [`blender/`](blender) | the scripts that build the house, the furniture, the trees and the light |
| [`src/`](src) | walking, doors, weather, the menu, and a test that plays the whole evening by itself |
| [`games/`](games) | the two games on the screens |
| [`data/`](data) | where every chair and every lamp stands |
| [`assets/`](assets), [`textures/`](textures) | the finished models and pictures |
| [`tools/`](tools) | building, testing, taking pictures |

A few things to try, in PowerShell 7:

```
pwsh tools/run.ps1 shots -Only hall,living    # takes pictures of rooms, into shots/
pwsh tools/run.ps1 test -Only floor           # checks that you can reach every bit of floor
pwsh tools/blender.ps1 build_house            # builds the house again (needs Blender)
```

Four scripts in `tools/` (`furnish.py`, `pack.py`, `textures.py`, `art.py`) are here to read, not to run. They need the original downloads and work files, which are not in this repository. Neither are the scripts that made the sounds.

## Unfinished, and honest about it

This is a concept. It can be walked from the attic to the tree house, but it is not done:

- Soft light is worked out ahead of time for the hall, the landing and the living room only. The other rooms are plainer.
- The views from the back yard and through the hall ask a lot of a graphics card.
- You can crawl under some tables, but not under the beds or the dining table.
- The controller works on paper. Nobody has held a real one yet.
- There is no finished game to download, only this project.

## Who made what

The chairs, the clocks, the wood grain, the brick: much of it was given away by the artists of [Poly Haven](https://polyhaven.com). Every one of them is named in **[CREDITS.md](CREDITS.md)**, with a link to each piece and what we changed.

The paintings, the children's marker drawings, the rugs, most of the wrapping paper and the flowers in the wallpaper were made with an image model, Z-Image Turbo. No person painted them, and the credits say exactly which ones.

The house, the other furniture, all sounds, all music and both games are our own. The sounds and the music are computed by scripts. Nothing was recorded.

The code is under the [MIT license](LICENSE), which covers the code only: use it for whatever you like. The borrowed pieces keep their own licenses, named in CREDITS.md. Our own pictures, models, sounds and music are not free to reuse: please ask first.

Merry Christmas. Close the door behind you, it's snowing.
