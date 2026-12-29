using System;
using System.Collections.Generic;
using System.Linq;
using Godot;

namespace BasementHorror;

/// <summary>
/// The Gaugeman. He walks in the reflection, only where the floor is wet; nothing stands above the water. He cannot see. He goes to
/// splashing. Close to you he waits, and takes you only if you move. The rules are the whole of this class; the body is at the end.
/// </summary>
public class Gaugeman
{
    public enum Mood { Away, Roam, Hunt, Wait, Leave }

    public const float Near = 2.3f;
    const float RoamSpeed = 1.25f, HuntSpeed = 4.1f, LeaveSpeed = 2.3f, WaitTime = 4.2f, Grace = .85f;

    public Mood Is = Mood.Away;
    public Vector3 At; public float Glow, Facing;
    public Action<string> Said;
    readonly World _w; readonly Random _r = new(4);
    Vector3 _goal; List<Vector3> _path = new(); float _timer, _deaf, _near, _elsewhere; int _flood = -1; bool _spared;

    public Gaugeman(World w) => _w = w;

    public bool Here => Is != Mood.Away;

    public string State() => $"{Is} timer {_timer:0.0} path {_path.Count} glow {Glow:0.0} elsewhere {_elsewhere:0.0} next {(_path.Count > 0 ? _path[0] : default)}";

    static float Flat(Vector3 a, Vector3 b) => new Vector2(a.X - b.X, a.Z - b.Z).Length();

    /// Puts him in the water that is nearest to the player, as far from the player as that water goes. False: there is none.
    public bool Appear(Vector3 player, float atLeast = 7)
    {
        var from = _w.NearestWet(player); if (from == null) return false;
        var steps = _w.WetSteps(from.Value);
        var far = Enumerable.Range(0, steps.Length).Where(i => steps[i] >= 0).Select(i => (i, d: Flat(World.Center(new(i % World.W, i / World.W)), player))).Where(x => x.d >= atLeast).OrderByDescending(x => x.d).Take(12).ToArray();
        if (far.Length == 0) return false;
        int k = far[_r.Next(far.Length)].i;
        At = World.Center(new(k % World.W, k / World.W)); Glow = 0; Is = Mood.Roam; _path.Clear(); _timer = 1; _deaf = 1.5f; _near = 0; _elsewhere = 0; _spared = false;
        return true;
    }

    public void Vanish() { Is = Mood.Away; _path.Clear(); }

    bool Go(Vector3 to)
    {
        var a = World.Cell(At); var end = _w.NearestWet(to, 4); if (end == null) return false;
        var steps = _w.WetSteps(end.Value); if (steps[a.Y * World.W + a.X] < 0) return false;
        _path.Clear(); var c = a;
        while (c != end.Value)
        {
            int best = steps[c.Y * World.W + c.X];
            foreach (var f in new[] { new Vector2I(1, 0), new(-1, 0), new(0, 1), new(0, -1) }) { var n = c + f; int s = n.X < 0 || n.Y < 0 || n.X >= World.W || n.Y >= World.H ? -1 : steps[n.Y * World.W + n.X]; if (s >= 0 && s < best) { c = n; break; } }
            _path.Add(World.Center(c));
        }
        _goal = to;
        if (_w.Wet(to)) { if (_path.Count > 0) _path.RemoveAt(_path.Count - 1); _path.Add(to); }
        else if (_path.Count == 0) _path.Add(World.Center(end.Value));
        return true;
    }

    /// A noise at a place that carries so far. He only hears it through water he can walk.
    public void Hear(Vector3 where, float carries)
    {
        if (Is == Mood.Away || _deaf > 0 || Flat(where, At) > carries) return;
        if (Is == Mood.Wait && Flat(where, _goal) < 1.2f) return;
        if (!Go(where)) return;
        if (Is != Mood.Hunt) Said?.Invoke("hunt");
        Is = Mood.Hunt;
    }

    void Leave(Vector3 player)
    {
        Is = Mood.Leave; _deaf = 2.5f; _spared = true; _near = 0;
        var steps = _w.WetSteps(World.Cell(At)); if (steps.Max() < 1) return;
        var far = Enumerable.Range(0, steps.Length).Where(i => steps[i] > 0).OrderByDescending(i => Flat(World.Center(new(i % World.W, i / World.W)), player)).Take(8).ToArray();
        int k = far[_r.Next(far.Length)]; Go(World.Center(new(k % World.W, k / World.W)));
        Said?.Invoke("leave");
    }

    /// One step of time. True: he has the player.
    public bool Tick(float dt, Vector3 player, bool playerWet, float playerSpeed)
    {
        if (Is == Mood.Away) { Glow = Mathf.MoveToward(Glow, 0, dt); return false; }
        _deaf -= dt;
        if (_flood != _w.FloodVersion) { _flood = _w.FloodVersion; _path.Clear(); if (!_w.Wet(At)) { if (!Appear(player)) Vanish(); return false; } }

        // Water he cannot reach from here is still his: he goes down and comes up there.
        var wet = _w.NearestWet(player); var cell = World.Cell(At);
        bool apart = wet != null && _w.WetSteps(wet.Value)[cell.Y * World.W + cell.X] < 0;
        _elsewhere = apart ? _elsewhere + dt : 0;
        if (_elsewhere > 2.5f) { Glow = Mathf.MoveToward(Glow, 0, dt * 1.5f); if (Glow <= 0 && !Appear(player)) Vanish(); return false; }
        Glow = Mathf.MoveToward(Glow, 1, dt * .8f);

        float d = Flat(player, At);
        if (Is is Mood.Roam && _path.Count == 0 && (_timer -= dt) <= 0)
        {
            var steps = _w.WetSteps(cell);
            var all = Enumerable.Range(0, steps.Length).Where(i => steps[i] > 0).Select(i => World.Center(new(i % World.W, i / World.W))).Where(p => Flat(p, player) > 4).ToArray();
            var some = all.Where(p => Flat(p, player) < 11).ToArray(); if (some.Length > 0 && _r.NextDouble() < .55) all = some;
            if (all.Length > 0) Go(all[_r.Next(all.Length)]);
            _timer = 1 + (float)_r.NextDouble() * 1.6f;
        }
        float speed = Is switch { Mood.Hunt => HuntSpeed, Mood.Leave => LeaveSpeed, Mood.Wait => 0, _ => RoamSpeed };
        if (Is == Mood.Hunt && playerWet && d < 1.35f || Is == Mood.Hunt && _path.Count == 0) { Is = Mood.Wait; _timer = WaitTime; _path.Clear(); Said?.Invoke("wait"); }
        float step = speed * dt;
        while (step > 0 && _path.Count > 0)
        {
            var to = _path[0]; to.Y = 0; float l = Flat(to, At);
            if (l > .02f) Facing = Mathf.LerpAngle(Facing, MathF.Atan2(to.X - At.X, to.Z - At.Z), MathF.Min(1, dt * 5));
            if (l <= step) { At = to; step -= l; _path.RemoveAt(0); } else { At = At.MoveToward(to, step); step = 0; }
        }
        if (Is == Mood.Wait)
        {
            Facing = Mathf.LerpAngle(Facing, MathF.Atan2(player.X - At.X, player.Z - At.Z), MathF.Min(1, dt * 2));
            if ((_timer -= dt) <= 0) Leave(player);
        }
        else if (Is == Mood.Leave && _path.Count == 0) { Is = Mood.Roam; _timer = 1; }

        // Beside you: moving in the water is what gives you away. A moment's grace, then never again.
        if (d > Near + .8f) _spared = false;
        if (playerWet && d < Near && !_spared) { _near += dt; if (_near < dt * 1.5f) Said?.Invoke("beside"); return playerSpeed > .3f && _near > Grace; }
        _near = 0;
        return false;
    }

    // ---- his body: a bell of wet oilskin, a hood, the depth board where a face should be, a measuring rod with a lamp on it

    public Node3D BodyNode => _body;
    Node3D _body, _rod; MeshInstance3D _halo; ShaderMaterial _haloMat; float _walk;

    public Node3D Body(World w)
    {
        var dim = new Color(.05f, 0, 1); var b = new Builder((_, _) => dim);
        w.Mats["himlamp"] = World.Surface((Texture2D)w.Mats["paint"].GetShaderParameter("tex"), 1.3f); w.Mats["himlamp"].SetShaderParameter("tint", new Vector3(.85f, 1f, .62f));
        w.Mats["face"].SetShaderParameter("emit", .5f);
        b.Tube("skin", new(0, .02f, 0), new(0, .75f, .02f), .62f, .50f, 11, false, .4f); b.Tube("skin", new(0, .75f, .02f), new(0, 1.35f, .06f), .50f, .42f, 11, false, .4f);
        b.Tube("skin", new(0, 1.35f, .06f), new(0, 1.62f, .16f), .42f, .20f, 11, false); // the stooped shoulders
        b.Tube("skin", new(0, 1.50f, .12f), new(0, 1.98f, .26f), .25f, .19f, 9, false, .3f); b.Tube("skin", new(0, 1.98f, .26f), new(0, 2.16f, .22f), .19f, .03f, 9, false);
        b.Sheet("face", new(-.12f, 1.42f, .40f), new(.24f, 0, 0), new(0, .52f, .06f), Vector3.Back, 1, true);
        b.Box("dark", new(-.15f, 1.38f, .37f), new(.15f, 1.98f, .41f));
        b.Tube("skin", new(.34f, 1.25f, .1f), new(.50f, .98f, .5f), .13f, .09f, 6); b.Tube("skin", new(-.34f, 1.25f, .1f), new(-.42f, .55f, .28f), .13f, .10f, 6);
        _body = b.Build(w.Mats, true);
        var r = new Builder((_, _) => dim);
        for (int i = 0; i < 10; i++) r.Tube(i % 2 == 0 ? "paper" : "red", new(.52f, .05f + i * .27f, .56f), new(.52f, .32f + i * .27f, .56f), .028f, .028f, 5, false);
        r.Box("himlamp", new(.43f, 1.98f, .66f), new(.61f, 2.22f, .84f)); r.Box("dark", new(.41f, 2.22f, .64f), new(.63f, 2.27f, .86f)); r.Box("dark", new(.41f, 1.94f, .64f), new(.63f, 1.98f, .86f)); r.Box("dark", new(.50f, 2.27f, .54f), new(.54f, 2.31f, .77f));
        _rod = r.Build(w.Mats, false); _body.AddChild(_rod);
        _haloMat = new ShaderMaterial { Shader = GD.Load<Shader>("res://games/horror/glow.gdshader") };
        _body.AddChild(_halo = new MeshInstance3D { Mesh = new QuadMesh { Size = new Vector2(2.6f, 2.6f), Material = _haloMat }, Position = new Vector3(.52f, 2.1f, .75f) });
        return _body;
    }

    public void Pose(float dt, Vector3 at, float facing, float glow, float speed)
    {
        _walk += dt * (1.2f + speed * 1.6f); float sway = MathF.Sin(_walk);
        _body.Visible = glow > .02f;
        _body.Position = at + new Vector3(0, -.03f * MathF.Abs(sway), 0);
        _body.Basis = Basis.FromScale(new Vector3(1, -1, 1)) * new Basis(Vector3.Up, facing) * new Basis(Vector3.Forward, sway * .035f * (speed > .1f ? 1 : .3f)) * Basis.FromScale(Vector3.One * Mathf.Lerp(.5f, 1, glow));
        _rod.Position = new Vector3(0, .05f * MathF.Max(0, MathF.Sin(_walk * .5f)), 0);
        _haloMat.SetShaderParameter("amount", glow * (.75f + .06f * MathF.Sin(_walk * .7f)));
    }
}
