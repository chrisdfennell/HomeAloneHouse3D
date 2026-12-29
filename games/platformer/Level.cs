using System;
using System.Collections.Generic;
using Godot;

namespace TvPlatformer;

/// <summary>One stop on the way through a level, in order. Used for the camera's idea of "ahead" and by the scripted player.</summary>
public sealed class Stop
{
    public Vector3 C; public Vector3 In = Vector3.Forward, Out = Vector3.Forward; public float Yaw, HalfLen, HalfWid, Radius, HIn, HOut, Gap;
    public Kin Body; public Muff Muff; public Sweeper Sweep; public Pendulum Pend; public bool Lamp;
    public Vector3 Top => Body is Mover ? Body.GlobalPosition : C;
    public float Reach(Vector3 d)
    {
        if (Radius > 0) return Radius;
        var l = new Basis(Vector3.Up, -Yaw) * d; float x = Mathf.Abs(l.X), z = Mathf.Abs(l.Z);
        return Mathf.Min(x < 1e-4f ? 999 : HalfWid / x, z < 1e-4f ? 999 : HalfLen / z);
    }
}

/// <summary>Lays out, runs and draws one level. Levels.cs says what is in them.</summary>
public sealed partial class Level : Node3D
{
    public readonly int Id;
    public readonly List<Stop> Route = new();
    public readonly List<Kin> Kins = new();
    public readonly List<Muff> Muffs = new();
    public readonly List<Sweeper> Sweeps = new();
    public readonly List<Pendulum> Pends = new();
    public readonly List<Candle> Candles = new();
    public readonly List<Lamp> Lamps = new();
    public readonly List<(Vector3 at, string key)> Hints = new();
    public Goal End; public Hero Hero; public Sfx Sound;
    public float Time; public int At = 0; public int Taken; public int LampAt = -1; public string Hint = "";
    public Vector3 StartAt; public float StartYaw;
    public event Action<int> Struck; public event Action Fell, Won, Lit;

    readonly StaticBody3D ground = new() { CollisionLayer = 1, CollisionMask = 0 };
    Geo g = new(); int since; readonly RandomNumberGenerator rng = new();
    Vector3 c; float yaw; Stop last;
    CpuParticles3D snow;

    public Level(int id) { Id = id; }

    public override void _Ready()
    {
        rng.Seed = (ulong)(Id * 977 + 5);
        AddChild(ground);
        Levels.Build(this);
        Flush();
        Surround();
        Flush();
        foreach (var k in Kins) { AddChild(k); if (k is Crumb cr) cr.Sound = Sound; k.Reset(); }
    }

    // ---- building ----

    Vector3 Dir => new(-Mathf.Sin(yaw), 0, -Mathf.Cos(yaw));
    void Flush() { if (g.Count > 0) AddChild(g.Node()); g = new Geo(); since = 0; }

    Stop Put(float halfLen, float halfWid, float r, float gap, float dy, float turn)
    {
        yaw += Mathf.DegToRad(turn);
        var s = new Stop { Yaw = yaw, HalfLen = halfLen, HalfWid = halfWid, Radius = r, In = Dir, Out = Dir, Gap = gap };
        s.HIn = s.HOut = s.Reach(Dir);
        if (last != null) { last.Out = Dir; last.HOut = last.Reach(Dir); c += Dir * (last.HOut + gap + s.HIn) + Vector3.Up * dy; }
        s.C = c; Route.Add(s); last = s;
        if (++since > 8) Flush();
        return s;
    }
    void Solid(Shape3D shape, Vector3 at, float turn) => ground.AddChild(new CollisionShape3D { Shape = shape, Transform = new(new Basis(Vector3.Up, turn), at) });

    public Level Start(float y) { StartYaw = 0; c = new(0, y, 0); return this; }

    /// <summary>A fixed platform: length, width, gap before it, step up, turn in degrees.</summary>
    public Level Block(float len, float wid, float gap = 0, float dy = 0, float turn = 0)
    {
        var s = Put(len / 2, wid / 2, 0, gap, dy, turn);
        if (Route.Count == 1) { StartAt = c + -Dir * (len / 2 - 1.6f); StartYaw = yaw; }
        Solid(new BoxShape3D { Size = new(wid, 1.1f, len) }, c + Vector3.Down * 0.55f, yaw);
        Slab(s, wid, len); return this;
    }
    public Level Disc(float r, float gap = 0, float dy = 0, float turn = 0)
    {
        var s = Put(0, 0, r, gap, dy, turn);
        Solid(new CylinderShape3D { Radius = r, Height = 1.1f }, c + Vector3.Down * 0.55f, yaw);
        Round(c, r, Route.Count); return this;
    }

    void Slab(Stop s, float wid, float len)
    {
        int n = Route.Count; g.At(c, yaw);
        if (Id == 1)
        {
            Color[] cols = { Pal.Night, Pal.Pine, Pal.Wood, Pal.Slate }; var col = cols[n % 4];
            g.Box(new(0, -0.55f, 0), new(wid, 1.1f, len), col, 0.1f).Box(new(0, -0.72f, 0), new(wid + 0.07f, 0.2f, len + 0.07f), Pal.Cream, 0.04f);
            g.SnowCap(Vector3.Zero, wid / 2, len / 2, n);
            Stack(wid, len, n);
        }
        else if (Id == 2)
        {
            if (n % 3 == 0)   // a chopping board
            {
                g.Box(new(0, -0.3f, 0), new(wid, 0.6f, len), Pal.Wood, 0.14f);
                for (int i = 1; i < 4; i++) g.Box(new(-wid / 2 + wid * i / 4, -0.298f, 0), new(0.05f, 0.61f, len * 0.96f), Pal.WoodDark, 0.005f);
                g.Box(new(0, -0.85f, 0), new(wid * 0.8f, 0.5f, len * 0.9f), Pal.Slate, 0.08f);
            }
            else   // a cookery book lying flat
            {
                var cover = (n % 3 == 1) ? Pal.Pine : Pal.Night;
                g.Box(new(0, -0.09f, 0), new(wid, 0.18f, len), cover, 0.05f).Box(new(0, -1.01f, 0), new(wid, 0.18f, len), cover, 0.05f);
                g.Box(new(-0.1f, -0.55f, 0), new(wid - 0.35f, 0.78f, len - 0.3f), Pal.Cream, 0.02f).Box(new(wid / 2 - 0.09f, -0.55f, 0), new(0.18f, 1.06f, len), cover, 0.06f);
                for (int i = 0; i < 4; i++) g.Box(new(-0.1f, -0.28f - i * 0.18f, 0), new(wid - 0.33f, 0.03f, len - 0.28f), Pal.Wood.Lerp(Pal.Cream, 0.55f), 0.005f);
                foreach (int k in new[] { -1, 1 }) g.Mt(1).Box(new(0, 0, k * (len / 2 - 0.35f)), new(wid * 0.86f, 0.03f, 0.1f), Pal.Brass, 0.01f).Mt();
            }
            Stack(wid, len, n);
        }
        else
        {
            int k = Mathf.Max(2, Mathf.RoundToInt(len / 1.1f));
            for (int i = 0; i < k; i++) g.Box(new(0, -0.16f - (i * 7 % 3) * 0.008f, -len / 2 + len * (i + 0.5f) / k), new(wid, 0.32f, len / k - 0.05f), Pal.Wood.Lerp(Pal.WoodDark, (i * 5 % 4) * 0.2f), 0.05f);
            foreach (int q in new[] { -1, 1 })
            {
                g.Box(new(q * (wid / 2 - 0.3f), -0.65f, 0), new(0.4f, 0.7f, len * 0.98f), Pal.WoodDark, 0.06f);
                foreach (int z in new[] { -1, 1 }) g.Mt(1).Box(new(q * (wid / 2 - 0.2f), -0.12f, z * (len / 2 - 0.2f)), new(0.5f, 0.3f, 0.5f), Pal.Brass, 0.05f).Mt();
            }
            Strut(len);
        }
        g.At(Vector3.Zero);
    }

    // what holds it up: toy cubes, tins, or a beam to the middle of the tower
    void Stack(float wid, float len, int n)
    {
        int cols = len > 7 ? 2 : 1; float s = Mathf.Min(wid * 0.62f, 2.6f);
        for (int k = 0; k < cols; k++)
        {
            float z = cols == 1 ? 0 : (k * 2 - 1) * len * 0.3f, y = -1.1f; var keep = g.T;
            for (int i = 0; i < 6; i++)
            {
                float h = Id == 1 ? s : s * 0.8f; g.T = keep * new Transform3D(new Basis(Vector3.Up, rng.RandfRange(-0.25f, 0.25f)), new(rng.RandfRange(-0.12f, 0.12f), y, z));
                if (Id == 1)
                {
                    Color[] q = { Pal.Slate, Pal.Pine, Pal.Night, Pal.Wood }; var cc = q[(n + i + k) % 4];
                    g.Box(new(0, -h / 2, 0), new(s, h, s), cc, 0.12f).Box(new(0, -h / 2, 0), new(s + 0.03f, h * 0.62f, s * 0.62f), Pal.Cream.Lerp(cc, 0.35f), 0.03f).Box(new(0, -h / 2, 0), new(s * 0.62f, h * 0.62f, s + 0.03f), Pal.Cream.Lerp(cc, 0.35f), 0.03f);
                }
                else Tin(new(0, -h, 0), s * 0.52f, h, n + i);
                y -= h;
            }
            g.T = keep;
        }
    }
    void Tin(Vector3 at, float r, float h, int n)
    {
        Color[] q = { Pal.Snow, Pal.Pine, Pal.Slate }; var b = q[n % 3];
        g.Mt(0.25f).Drum(at, r, h, b, 24, 0.06f).Mt().Drum(at + Vector3.Up * h * 0.3f, r + 0.02f, h * 0.4f, b == Pal.Snow ? Pal.Night : Pal.Cream, 24, 0.02f).Mt(0.8f).Drum(at + Vector3.Up * h * 0.86f, r + 0.05f, h * 0.12f, Pal.Brass, 24, 0.03f).Mt();
    }
    void Strut(float len)
    {
        var keep = g.T; g.T = Transform3D.Identity;
        var a = c + Vector3.Down * 0.9f; var mid = TowerMid; mid.Y = a.Y - 5; g.Rod(a, a.Lerp(mid, 0.8f), 0.2f, Pal.WoodDark, 8);
        g.T = keep;
    }
    public Vector3 TowerMid;

    void Round(Vector3 at, float r, int n)
    {
        g.At(at, yaw);
        if (Id == 1)
        {
            g.Drum(new(0, -1.1f, 0), r, 1.1f, n % 2 == 0 ? Pal.Wood : Pal.Pine, 28, 0.12f).Drum(new(0, -0.82f, 0), r + 0.04f, 0.2f, Pal.Cream, 28, 0.04f).SnowCap(Vector3.Zero, r, 0, n);
            Stack(r * 1.5f, r * 1.5f, n);
        }
        else if (Id == 2)
        {
            Tin(new(0, -1.1f, 0), r - 0.05f, 1.1f, n); g.Mt(0.2f).Drum(new(0, -0.06f, 0), r, 0.06f, Pal.Snow, 28, 0.02f).Mt().Drum(new(0, -0.04f, 0), r * 0.7f, 0.045f, Pal.Ice, 28, 0.01f);
            Stack(r * 1.5f, r * 1.5f, n);
        }
        else
        {
            g.Drum(new(0, -0.5f, 0), r, 0.5f, Pal.Wood, 28, 0.08f).Mt(1).Drum(new(0, -0.42f, 0), r + 0.06f, 0.28f, Pal.Brass, 28, 0.04f).Drum(new(0, 0, 0), r * 0.5f, 0.012f, Pal.Brass, 24, 0.004f).Mt();
            g.Drum(new(0, -1.1f, 0), r * 0.5f, 0.6f, Pal.WoodDark, 16, 0.08f); Strut(r);
        }
        g.At(Vector3.Zero);
    }

    // ---- things that move ----

    T Kinetic<T>(T k, Shape3D shape, float thick, Geo model, Stop s) where T : Kin
    {
        k.Setup(c, yaw, shape, thick); if (model != null) k.Skin.AddChild(model.Node()); s.Body = k; Kins.Add(k); return k;
    }

    /// <summary>A tray on a brass rail. (right, up, ahead) is where it goes.</summary>
    public Level Move(float len, float wid, float gap, float dy, Vector3 way, float period, float turn = 0, float phase = 0)
    {
        var s = Put(len / 2, wid / 2, 0, gap, dy, turn);
        var m = new Geo().Box(new(0, -0.3f, 0), new(wid, 0.6f, len), Pal.Pine, 0.1f).Box(new(0, -0.02f, 0), new(wid - 0.5f, 0.06f, len - 0.5f), Pal.Cream, 0.02f).Box(new(0, 0.0f, 0), new(wid - 0.8f, 0.05f, len - 0.8f), Pal.Pine.Lerp(Pal.Cream, 0.15f), 0.02f);
        foreach (int q in new[] { -1, 1 }) m.Mt(1).Rod(new(q * wid / 2, -0.3f, -len / 2), new(q * wid / 2, -0.3f, len / 2), 0.12f, Pal.Brass, 10).Mt();
        var world = new Basis(Vector3.Up, yaw) * new Vector3(way.X, way.Y, -way.Z);
        var k = Kinetic(new Mover { Way = world, Period = period, Phase = phase }, new BoxShape3D { Size = new(wid, 0.6f, len) }, 0.6f, m, s);
        g.At(Vector3.Zero).Mt(1).Rod(c + Vector3.Down * 0.75f, c + world + Vector3.Down * 0.75f, 0.07f, Pal.Brass, 8).Ball(c + Vector3.Down * 0.75f, Vector3.One * 0.2f, Pal.Brass, 10).Ball(c + world + Vector3.Down * 0.75f, Vector3.One * 0.2f, Pal.Brass, 10).Mt();
        c += world; return this;
    }
    public Level Biscuit(float r, float gap, float dy = 0, float turn = 0)
    {
        var s = Put(0, 0, r, gap, dy, turn);
        var m = new Geo().Cut(Vector3.Zero, Geo.Scallop(r + 0.1f, 12, 0.16f), -0.5f, 0, Pal.Biscuit, 0.1f, true).Cut(Vector3.Zero, Geo.Scallop(r * 0.78f, 12, 0.1f), 0, 0.04f, Pal.Cream, 0.03f, true);
        for (int i = 0; i < 6; i++) { float a = i * Mathf.Tau / 6; m.Ball(new(Mathf.Cos(a) * r * 0.5f, 0.04f, Mathf.Sin(a) * r * 0.5f), new(0.12f, 0.05f, 0.12f), Pal.WoodDark, 8); }
        for (int i = 0; i < 3; i++) { float a = i * 2.2f + 0.4f; m.Box(new(Mathf.Cos(a) * r * 0.88f, -0.2f, Mathf.Sin(a) * r * 0.88f), new(0.05f, 0.44f, 0.2f), Pal.WoodDark, 0.01f); }
        Kinetic(new Crumb(), new CylinderShape3D { Radius = r, Height = 0.5f }, 0.5f, m, s); return this;
    }
    public Level Sleep(float len, float wid, float gap, float dy = 0, float turn = 0)
    {
        var s = Put(len / 2, wid / 2, 0, gap, dy, turn);
        void Face(Geo m, bool awake)
        {
            float f = Mathf.Min(len, wid) * 0.5f; var flat = new Basis(Vector3.Right, -Mathf.Pi / 2);
            void One(Transform3D at)
            {
                var ink = awake ? Pal.Ink : Pal.Snow; if (!awake) m.Mt(0, 1);
                foreach (int q in new[] { -1, 1 })
                {
                    m.At(at * new Transform3D(Basis.Identity, new(q * f * 0.42f, f * 0.12f, 0.02f)));
                    if (awake) m.Ball(Vector3.Zero, new(f * 0.13f, f * 0.2f, 0.03f), ink, 14); else m.Arc(Vector3.Zero, f * 0.2f, f * 0.04f, Mathf.Pi * 1.08f, Mathf.Pi * 1.92f, ink, 10, 6);
                }
                m.At(at * new Transform3D(Basis.Identity, new(0, -f * 0.28f, 0.02f)));
                if (awake) m.Arc(Vector3.Zero, f * 0.2f, f * 0.04f, Mathf.Pi * 1.1f, Mathf.Pi * 1.9f, ink, 10, 6); else m.Ball(Vector3.Zero, new(f * 0.07f, f * 0.07f, 0.03f), ink, 10);
                m.Mt();
            }
            One(new(flat, new(0, 0, 0))); m.At(Vector3.Zero);
        }
        var doz = new Geo().Box(new(0, -0.45f, 0), new(wid, 0.9f, len), Pal.Ice, 0.14f); Face(doz, false);
        var up = new Geo().Mt(0, 0.1f).Box(new(0, -0.45f, 0), new(wid, 0.9f, len), Pal.Ice, 0.14f).Box(new(0, -0.5f, 0), new(wid + 0.06f, 0.2f, len + 0.06f), Pal.Snow, 0.04f).Mt(); Face(up, true);
        var k = Kinetic(new Sleeper(), new BoxShape3D { Size = new(wid, 0.9f, len) }, 0.9f, null, s);
        k.Skin.AddChild(k.Dozing = doz.Node(Geo.Ghost, false)); k.Skin.AddChild(k.Up = up.Node()); return this;
    }
    public Level Cog(float r, float gap, float dy, float spin, float turn = 0)
    {
        var s = Put(0, 0, r, gap, dy, turn); int teeth = Mathf.RoundToInt(r * 5);
        var m = new Geo().Mt(0.85f).Cut(Vector3.Zero, Geo.Cog(r + 0.3f, teeth, 0.38f), -0.5f, -0.04f, Pal.Brass, 0.06f).Mt().Drum(new(0, -0.1f, 0), r * 0.86f, 0.1f, Pal.Wood, 28, 0.03f);
        for (int i = 0; i < 6; i++) { float a = i * Mathf.Tau / 6; m.Mt(0.85f).Rod(new(Mathf.Cos(a) * r * 0.2f, -0.03f, Mathf.Sin(a) * r * 0.2f), new(Mathf.Cos(a) * r * 0.84f, -0.03f, Mathf.Sin(a) * r * 0.84f), 0.055f, Pal.Brass, 6); }
        m.Mt(1).Drum(new(0, -0.1f, 0), r * 0.24f, 0.13f, Pal.Brass, 16, 0.03f).Mt();
        Kinetic(new Gear { Spin = spin }, new CylinderShape3D { Radius = r + 0.1f, Height = 0.5f }, 0.5f, m, s);
        g.At(Vector3.Zero).Drum(c + Vector3.Down * 9, 0.35f, 8.5f, Pal.WoodDark, 12); return this;
    }

    // ---- things on the last platform ----

    public Level Hush(float side = 1, float phase = 0)   // a Muff, pacing across the way
    {
        var x = Dir.Cross(Vector3.Up); float w = (last.Radius > 0 ? last.Radius : last.HalfWid) - 0.85f;
        var m = new Muff { A = c - x * w * side, B = c + x * w * side, Phase = phase }; Muffs.Add(m); last.Muff = m; AddChild(m); return this;
    }
    public Level Sweep(float spin, int arms = 1)
    {
        var s = new Sweeper { Reach = last.Radius - 0.5f, Spin = spin, Arms = arms, Position = c, Phase = last.Yaw + 1.5f }; Sweeps.Add(s); last.Sweep = s; AddChild(s);
        Solid(new CylinderShape3D { Radius = 0.4f, Height = 1.2f }, c + Vector3.Up * 0.5f, 0); return this;
    }
    public Level Pend(float period, float phase = 0)
    {
        var p = new Pendulum { Period = period, Phase = phase, Transform = new(new Basis(Vector3.Up, yaw), c + Vector3.Up * (Pendulum.Long + 0.75f)) }; Pends.Add(p); last.Pend = p; AddChild(p); return this;
    }
    public Level Rest()
    {
        var x = Dir.Cross(Vector3.Up); float w = (last.Radius > 0 ? last.Radius * 0.75f : last.HalfWid - 0.5f);
        var l = new Lamp { Spawn = c + Vector3.Up * 0.02f, Yaw = yaw, Transform = new(new Basis(Vector3.Up, yaw), c + x * w) }; Lamps.Add(l); last.Lamp = true; AddChild(l); return this;
    }
    public Level Say(string key) { Hints.Add((c, key)); return this; }
    void Wax(Vector3 at) { var k = new Candle { Home = at + Vector3.Up * 0.85f, Seed = Candles.Count * 0.7f }; Candles.Add(k); AddChild(k); }
    /// <summary>A row of candles along the last platform, off to one side by x.</summary>
    public Level Row(int n, float x = 0, float up = 0)
    {
        var side = Dir.Cross(Vector3.Up); float h = Mathf.Max(0, last.HIn - 1.1f);
        for (int i = 0; i < n; i++) Wax(c + side * x + Dir * (n == 1 ? 0 : Mathf.Lerp(-h, h, i / (n - 1f))) + Vector3.Up * up); return this;
    }
    /// <summary>Candles in the air over the gap that comes next (its length and climb).</summary>
    public Level Hop(float gap, float dy, int n = 1, float up = 1.3f, float turn = 0)
    {
        var a = yaw + Mathf.DegToRad(turn); var d = new Vector3(-Mathf.Sin(a), 0, -Mathf.Cos(a)); float e = last.Reach(d);
        for (int i = 0; i < n; i++) { float u = (i + 1f) / (n + 1); Wax(c + d * (e + gap * u) + Vector3.Up * (dy * u + up * Mathf.Sin(u * Mathf.Pi))); } return this;
    }
    /// <summary>A small island beside the way with candles for whoever looks around.</summary>
    public Level Aside(float side, float gap, float dy, int n)
    {
        var x = Dir.Cross(Vector3.Up) * Mathf.Sign(side); float r = 1.35f, e = last.Reach(x); var at = c + x * (e + gap + r) + Vector3.Up * dy;
        Solid(new CylinderShape3D { Radius = r, Height = 1.1f }, at + Vector3.Down * 0.55f, 0); var keep = c; c = at; Round(at, r, Route.Count + 1); c = keep;
        for (int i = 0; i < n; i++) { float t = i * Mathf.Tau / n; Wax(at + (n == 1 ? Vector3.Zero : new Vector3(Mathf.Cos(t), 0, Mathf.Sin(t)) * 0.65f)); }
        extra.Add(at); return this;
    }
    readonly List<Vector3> extra = new();
    public Level Finish() { End = new Goal { Transform = new(new Basis(Vector3.Up, yaw), c + Dir * (last.HIn - 2.2f)) }; AddChild(End); return this; }

    // ---- running ----

    public void Step(float dt)
    {
        Time += dt;
        foreach (var k in Kins) k.Step(dt, Time);
        foreach (var m in Muffs) m.Step(dt, Time);
        foreach (var s in Sweeps) s.Step(Time);
        foreach (var p in Pends) p.Step(Time);
    }

    /// <summary>After Bim has moved: what did he touch?</summary>
    public void Touch(float dt)
    {
        var p = Hero.GlobalPosition;
        for (int i = Mathf.Max(0, At - 3); i < Mathf.Min(Route.Count, At + 4); i++) if (Dist(i, p) < Dist(At, p) - 0.3f) At = i;
        if (Hero.Frozen) return;
        var mid = p + Vector3.Up * 0.6f;
        foreach (var k in Candles)
            if (!k.Taken && k.Home.DistanceSquaredTo(mid) < 1.35f) { k.Take(Hero); Taken++; Sound?.Play("collect", 1 + (Taken % 8) * 0.045f); if (Taken % 10 == 0 && Hero.Health < 3) Hero.Health++; }
        for (int i = 0; i < Lamps.Count; i++)
        {
            var l = Lamps[i]; if (i <= LampAt || l.Spawn.DistanceTo(p) > 3.2f || !Hero.Grounded) continue;
            for (int j = 0; j <= i; j++) if (!Lamps[j].Lit) Lamps[j].Set(true);
            LampAt = i; Hero.Health = 3; Sound?.Play("checkpoint"); Lit?.Invoke();
        }
        foreach (var m in Muffs)
        {
            if (!m.Alive) continue; var d = p - m.Pos; float flat = new Vector2(d.X, d.Z).Length();
            if (flat < 0.95f && d.Y > 0.45f && d.Y < 1.15f && Hero.Vel.Y <= 0.1f && !Hero.Grounded) { Hero.Bounce(11.5f); Sound?.Play("jump", 0.8f); }
            else if (flat < 0.92f && d.Y > -0.9f && d.Y < 0.6f) Harm(m.Pos);
        }
        foreach (var s in Sweeps) if (s.Hits(p, Time)) Harm(s.GlobalPosition);
        foreach (var b in Pends) if (b.Hits(p, Time)) Harm(b.Bob(Time));
        if (p.Y < Floor - 9) { Fell?.Invoke(); return; }
        if (End != null && !End.Rung && End.GlobalPosition.DistanceTo(p) < 2.1f && Hero.Grounded) { End.Rung = true; Won?.Invoke(); }
        Hint = ""; float best = 5.5f;
        foreach (var (at, key) in Hints) { float d = at.DistanceTo(p); if (d < best) { best = d; Hint = key; } }
    }
    float Dist(int i, Vector3 p) { var s = Route[i]; var d = p - s.Top; d.Y *= 1.6f; return d.Length() - Mathf.Max(s.HIn, s.Radius) * 0.7f; }
    float Floor => LampAt < 0 ? StartAt.Y : Lamps[LampAt].Spawn.Y;
    void Harm(Vector3 from) { if (Hero.Hurt > 0) return; Hero.Knock(from); Hero.Health--; Struck?.Invoke(Hero.Health); }

    public float EndYaw => End.Rotation.Y;
    public float Ahead { get { var a = Route[At].Out + Route[Mathf.Min(At + 1, Route.Count - 1)].Out * 0.6f; return Mathf.Atan2(-a.X, -a.Z); } }

    public void Ring(Vector3 at, float r)
    {
        foreach (var k in Kins) if (k is Sleeper s && s.GlobalPosition.DistanceTo(at) < r + 1.2f) s.Wake();
        foreach (var m in Muffs) if (m.Alive && m.Pos.DistanceTo(at) < r * 0.75f) { m.Off(); Sound?.Play("enemy_down"); }
    }

    public (Vector3 at, float yaw) Spawn => LampAt < 0 ? (StartAt, StartYaw) : (Lamps[LampAt].Spawn, Lamps[LampAt].Yaw);
    public void Again() { foreach (var k in Kins) if (k is Crumb or Sleeper) k.Reset(); for (int i = 0; i < Route.Count; i++) if (Route[i].C.DistanceTo(Spawn.at) < 1) At = i; }

    /// <summary>Goes on where an earlier visit stopped.</summary>
    public void Restore(int lamp, bool[] taken, float time)
    {
        LampAt = lamp; for (int i = 0; i <= lamp; i++) Lamps[i].Set(true);
        for (int i = 0; i < Candles.Count && i < taken.Length; i++) if (taken[i]) { Candles[i].Taken = true; Candles[i].Visible = false; Taken++; }
        Time = time; Again();
    }

    public void Draw(float dt, float frac)
    {
        foreach (var k in Kins) k.Draw(dt, frac);
        foreach (var m in Muffs) m.Draw(dt, frac);
        foreach (var s in Sweeps) s.Draw(frac);
        foreach (var p in Pends) p.Draw(frac);
        foreach (var k in Candles) k.Draw(dt, Time);
        foreach (var l in Lamps) l.Draw(dt);
        End?.Draw(dt, Time);
        if (hands != null) { hands[0].Rotation = new(0, 0, -Time * 0.02f); hands[1].Rotation = new(0, 0, -Time * 0.24f); }
        for (int i = 0; i < wheels.Count; i++) wheels[i].Rotation = new(0, wheels[i].Rotation.Y + dt * (i % 2 == 0 ? 0.25f : -0.35f), 0);
        if (snow != null) snow.GlobalPosition = Hero.Shown + Vector3.Up * 9;
    }
}
