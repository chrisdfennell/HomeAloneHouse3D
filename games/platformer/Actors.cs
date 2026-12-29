using System;
using Godot;

namespace TvPlatformer;

/// <summary>Something solid that moves. Its origin is the middle of its top. A static body moved by hand: the engine sees the new place in
/// the same step, and Bim is carried by exactly the same amount.</summary>
public partial class Kin : StaticBody3D
{
    public readonly Node3D Skin = new() { TopLevel = true };
    protected Transform3D prev, cur;
    protected CollisionShape3D shape;
    public float YawStep { get; protected set; }
    public Vector3 Home;
    public float HomeYaw;

    public Kin() { CollisionLayer = 1; CollisionMask = 0; AddChild(Skin); }
    public void Setup(Vector3 at, float yaw, Shape3D s, float thick)
    {
        Home = at; HomeYaw = yaw;
        AddChild(shape = new CollisionShape3D { Shape = s, Position = new(0, -thick / 2, 0) });
        prev = cur = new(new Basis(Vector3.Up, yaw), at); Transform = cur;
    }
    public Vector3 Carry(Vector3 p) => cur * (prev.AffineInverse() * p);
    protected void MoveTo(Transform3D t) { prev = cur; cur = t; Transform = t; }
    public virtual void Stood() { }
    public virtual void Step(float dt, float time) { }
    public virtual void Reset() { }
    public virtual void Draw(float dt, float frac) => Skin.GlobalTransform = prev.InterpolateWith(cur, frac);
}

public partial class Mover : Kin
{
    public Vector3 Way; public float Period = 6, Phase;
    public static float Slide(float u) { u -= Mathf.Floor(u); float t = u < 0.5f ? u * 2 : 2 - u * 2; return Mathf.SmoothStep(0.14f, 0.86f, t); }
    public Vector3 At(float time) => Home + Way * Slide(time / Period + Phase);
    public override void Step(float dt, float time) => MoveTo(new(cur.Basis, At(time)));
}

public partial class Gear : Kin
{
    public float Spin = 0.5f; float yaw;
    public override void Step(float dt, float time) { YawStep = Spin * dt; yaw = Mathf.PosMod(HomeYaw + Spin * time, Mathf.Tau); MoveTo(new(new Basis(Vector3.Up, yaw), Home)); }
}

/// <summary>Holds for a moment, then crumbles away; a fresh one is there again a little later.</summary>
public partial class Crumb : Kin
{
    public Sfx Sound; float t; int state; const float Hold = 0.75f, Gone = 2.6f;
    public bool Solid => state < 2;
    public override void Stood() { if (state == 0) { state = 1; t = 0; Sound?.Play("crumble"); } }
    public override void Step(float dt, float time)
    {
        t += dt;
        if (state == 1 && t > Hold) { state = 2; t = 0; shape.Disabled = true; }
        else if (state == 2 && t > Gone) Reset();
    }
    public override void Reset() { state = 0; t = 0; shape.Disabled = false; }
    public override void Draw(float dt, float frac)
    {
        var at = cur; float s = 1;
        if (state == 1) at.Origin += new Vector3(Mathf.Sin(t * 47) * 0.035f, -t * 0.1f, Mathf.Cos(t * 39) * 0.035f);
        if (state == 2) { at.Origin += Vector3.Down * (t * t * 11); at.Basis *= new Basis(Vector3.Right, t * 0.8f); s = Mathf.Max(0.001f, 1 - t * 1.1f); }
        if (state == 0 && t < 0.35f) s = Mathf.SmoothStep(0.001f, 1, t / 0.35f);
        Skin.GlobalTransform = new(at.Basis.Scaled(Vector3.One * s), at.Origin); Skin.Visible = s > 0.01f;
    }
}

/// <summary>A toy block that sleeps until it hears the chime. Awake it is solid; when it gets drowsy it sinks and trembles.</summary>
public partial class Sleeper : Kin
{
    public const float AwakeFor = 6; public Node3D Dozing, Up; public float Left { get; private set; } float pop;
    public bool Awake => Left > 0;
    public void Wake() { if (Left <= 0) pop = 1; Left = AwakeFor; shape.Disabled = false; Show2(); }
    public void Show2() { Dozing.Visible = !Awake; Up.Visible = Awake; }
    public override void Step(float dt, float time)
    {
        if (Left <= 0) return;
        Left -= dt;
        if (Left <= 0) Reset();
    }
    public override void Reset() { Left = 0; shape.Disabled = true; Show2(); }
    public override void Draw(float dt, float frac)
    {
        pop = Mathf.MoveToward(pop, 0, dt * 3);
        var at = cur; float s = 1 + Mathf.Sin(pop * Mathf.Pi) * 0.1f;
        if (Awake && Left < 1.8f) { float u = 1 - Left / 1.8f; at.Origin += new Vector3(Mathf.Sin(Left * 26) * 0.03f * u, -0.16f * u * u, 0); }
        Skin.GlobalTransform = new(at.Basis.Scaled(Vector3.One * s), at.Origin);
    }
}

/// <summary>A lump of grey felt in earmuffs that shuffles to and fro. It hurts to touch, is springy from above, and the chime knocks its earmuffs off.</summary>
public partial class Muff : Node3D
{
    public Vector3 A, B; public bool Alive = true; float t, gone; Node3D felt = new(), muffs = new(), open = new(), shut = new(); Vector3 before, now; float yaw;
    public float Phase;
    public Vector3 Pos => now;
    public static void Model(Node3D felt, Node3D muffs, Node3D open, Node3D shut)
    {
        var g = new Geo().Lathe(Vector3.Zero, Pal.Felt, 20, 0, 0, 0.55f, 0, 0.66f, 0.1f, 0.63f, 0.34f, 0.5f, 0.68f, 0.3f, 0.9f, 0, 0.98f);
        for (int i = 0; i < 9; i++) { float a = i * 0.7f; g.Ball(new(Mathf.Cos(a) * 0.62f, 0.05f, Mathf.Sin(a) * 0.62f), new(0.17f, 0.09f, 0.17f), Pal.Felt.Lerp(Pal.Slate, 0.4f), 8); }
        felt.AddChild(g.Node());
        var c = new Geo();
        foreach (int s in new[] { -1, 1 }) c.At(new(new Basis(Vector3.Back, 0), new(s * 0.2f, 0.52f, -0.535f))).Arc(Vector3.Zero, 0.085f, 0.022f, Mathf.Pi * 1.1f, Mathf.Pi * 1.9f, Pal.Ink, 8, 6);
        c.At(Vector3.Zero).Box(new(0, 0.33f, -0.62f), new(0.17f, 0.035f, 0.03f), Pal.Ink, 0.01f);
        shut.AddChild(c.Node(null, false));
        var o = new Geo();
        foreach (int s in new[] { -1, 1 }) o.Ball(new(s * 0.2f, 0.55f, -0.54f), new(0.1f, 0.12f, 0.05f), Pal.Snow, 12).Ball(new(s * 0.2f, 0.55f, -0.585f), new(0.045f, 0.06f, 0.03f), Pal.Ink, 10);
        o.Ball(new(0, 0.32f, -0.62f), new(0.06f, 0.07f, 0.03f), Pal.Ink, 10);
        open.AddChild(o.Node(null, false)); open.Visible = false;
        var m = new Geo().Arc(new(0, 0.5f, 0), 0.62f, 0.05f, 0, Mathf.Pi, Pal.Cream, 16, 6);
        foreach (int s in new[] { -1, 1 }) m.At(new(new Basis(Vector3.Back, Mathf.Pi / 2), new(s * 0.64f, 0.48f, 0))).Drum(new(0, -0.09f, 0), 0.25f, 0.18f, Pal.Berry, 16, 0.07f);
        muffs.AddChild(m.Node());
        felt.AddChild(shut); felt.AddChild(open);
    }
    public override void _Ready() { TopLevel = true; Model(felt, muffs, open, shut); AddChild(felt); AddChild(muffs); now = before = A; }
    public Vector3 At(float time) { float u = Mathf.PosMod(time * 1.5f / A.DistanceTo(B) * 0.5f + Phase, 1); return A.Lerp(B, Mathf.SmoothStep(0.05f, 0.95f, u < 0.5f ? u * 2 : 2 - u * 2)); }
    public void Step(float dt, float time)
    {
        before = now;
        if (!Alive) { gone += dt; return; }
        t = time; now = At(time);
        var d = now - before; if (d.LengthSquared() > 1e-6f) yaw = Mathf.LerpAngle(yaw, Mathf.Atan2(-d.X, -d.Z), 0.08f);
    }
    public void Off() { Alive = false; gone = 0; shut.Visible = false; open.Visible = true; }
    public void Draw(float dt, float frac)
    {
        if (!Alive && gone > 1.5f) { Visible = false; return; }
        GlobalTransform = new(new Basis(Vector3.Up, yaw), before.Lerp(now, frac));
        float w = Mathf.Sin(t * 7);
        if (Alive) { felt.Scale = muffs.Scale = new(1 + w * 0.05f, 1 - w * 0.07f, 1 + w * 0.05f); return; }
        // the earmuffs fly off, the lump wakes, shrinks and drifts away like a snowflake
        muffs.Position = new(gone * 1.2f, 0.2f + gone * 4.5f - gone * gone * 7, gone * 1.5f); muffs.Rotation = new(gone * 5, 0, gone * 4);
        float s = Mathf.Max(0.01f, 1 - Mathf.SmoothStep(0.45f, 1.5f, gone));
        felt.Scale = Vector3.One * s * (1 + 0.15f * Mathf.Sin(Mathf.Min(gone * 9, Mathf.Pi))); felt.Position = new(0, Mathf.SmoothStep(0.4f, 1.5f, gone) * 1.6f, 0); felt.Rotation = new(0, gone * 3, 0);
    }
}

/// <summary>Striped arms that turn round a post at knee height: jump over them.</summary>
public partial class Sweeper : Node3D
{
    public float Reach = 3, Spin = 1.4f, Phase; public int Arms = 1; readonly Node3D turn = new(); float before, now;
    public float Angle(float time) => Phase + Spin * time;
    public static Geo Stripes(Geo g, Vector3 a, Vector3 b, float r, int n)
    {
        for (int i = 0; i < n; i++) g.Rod(a.Lerp(b, i / (float)n), a.Lerp(b, (i + 1f) / n), r, i % 2 == 0 ? Pal.Berry : Pal.Cream, 12);
        return g;
    }
    public override void _Ready()
    {
        var g = new Geo();
        for (int i = 0; i < Arms; i++)
        {
            float a = Mathf.Tau * i / Arms; var d = new Vector3(-Mathf.Sin(a), 0, -Mathf.Cos(a));
            Stripes(g, d * 0.3f + Vector3.Up * 0.42f, d * Reach + Vector3.Up * 0.42f, 0.2f, 7);
            g.Ball(d * (Reach + 0.05f) + Vector3.Up * 0.42f, Vector3.One * 0.24f, Pal.Berry, 12);
        }
        turn.AddChild(g.Node()); AddChild(turn);
        AddChild(new Geo().Drum(Vector3.Zero, 0.4f, 0.75f, Pal.WoodDark, 16, 0.1f).Mt(1).Ball(new(0, 0.85f, 0), Vector3.One * 0.22f, Pal.Brass, 14).Node());
    }
    public void Step(float time) { before = now; now = Angle(time); }
    public bool Hits(Vector3 p, float time)
    {
        var d = p - GlobalPosition; if (d.Y > 0.6f || d.Y < -0.8f) return false;
        float r = new Vector2(d.X, d.Z).Length(); if (r > Reach + 0.4f || r < 0.35f) return false;
        for (int i = 0; i < Arms; i++)
        {
            float a = Angle(time) + Mathf.Tau * i / Arms; var u = new Vector3(-Mathf.Sin(a), 0, -Mathf.Cos(a));
            float along = d.X * u.X + d.Z * u.Z, off = Mathf.Abs(d.X * u.Z - d.Z * u.X);
            if (along > 0 && off < 0.46f) return true;
        }
        return false;
    }
    public void Draw(float frac) => turn.Rotation = new(0, Mathf.Lerp(before, now, frac), 0);
}

/// <summary>A heavy striped weight that swings across the way.</summary>
public partial class Pendulum : Node3D
{
    public const float Long = 6; public float Period = 2.8f, Phase, Swing = 0.85f; readonly Node3D arm = new(); float before, now;
    public float Angle(float time) => Swing * Mathf.Sin(Mathf.Tau * (time / Period + Phase));
    public Vector3 Bob(float time) { float a = Angle(time); return GlobalTransform * new Vector3(Mathf.Sin(a) * Long, -Mathf.Cos(a) * Long, 0); }
    public override void _Ready()
    {
        var g = new Geo().Mt(1).Rod(Vector3.Zero, new(0, -Long + 0.5f, 0), 0.07f, Pal.Brass);
        g.At(new(new Basis(Vector3.Right, Mathf.Pi / 2), new(0, -Long, 0))).Mt();
        g.Drum(new(0, -0.24f, 0), 0.8f, 0.48f, Pal.Berry, 28, 0.12f).Drum(new(0, -0.27f, 0), 0.55f, 0.54f, Pal.Cream, 24, 0.04f).Drum(new(0, -0.3f, 0), 0.3f, 0.6f, Pal.Berry, 20, 0.04f);
        arm.AddChild(g.Node()); AddChild(arm);
        AddChild(new Geo().Rod(new(-4.6f, 0, 0), new(4.6f, 0, 0), 0.16f, Pal.WoodDark, 10).Mt(1).Ball(new(-4.6f, 0, 0), Vector3.One * 0.26f, Pal.Brass, 12).Ball(new(4.6f, 0, 0), Vector3.One * 0.26f, Pal.Brass, 12)
            .Ball(Vector3.Zero, Vector3.One * 0.3f, Pal.Brass, 14).Mt().Rod(new(-4.6f, 0, 0), new(-4.6f, -20, 0), 0.14f, Pal.WoodDark, 8).Rod(new(4.6f, 0, 0), new(4.6f, -20, 0), 0.14f, Pal.WoodDark, 8).Node());
    }
    public void Step(float time) { before = now; now = Angle(time); }
    public bool Hits(Vector3 p, float time) => Bob(time).DistanceTo(p + Vector3.Up * 0.55f) < 1.15f;
    public void Draw(float frac) => arm.Rotation = new(0, 0, Mathf.Lerp(before, now, frac));
}

/// <summary>A beeswax candle to collect.</summary>
public partial class Candle : Node3D
{
    public Vector3 Home; public bool Taken; float fly; Hero to; public float Seed; static ArrayMesh mesh; static Mesh halo;
    public static void Release() { mesh = null; halo = null; }
    public static Geo Model(Geo g, Vector3 at, float s = 1)
    {
        var keep = g.T; g.T = g.T * new Transform3D(Basis.FromScale(Vector3.One * s), at);
        g.Mt(1).Drum(new(0, -0.3f, 0), 0.24f, 0.06f, Pal.Brass, 16, 0.02f);
        g.Mt(0, 0.12f).Drum(new(0, -0.24f, 0), 0.14f, 0.42f, Pal.Cream, 14, 0.03f).Ball(new(0.1f, 0.06f, 0.08f), new(0.05f, 0.11f, 0.05f), Pal.Cream, 8).Ball(new(-0.11f, 0.1f, 0.04f), new(0.045f, 0.07f, 0.045f), Pal.Cream, 8);
        g.Mt(0, 1.3f).Lathe(new(0, 0.2f, 0), Pal.Flame, 12, 0, 0, 0.07f, 0.05f, 0.085f, 0.11f, 0.05f, 0.2f, 0, 0.32f).Mt();
        g.T = keep; return g;
    }
    public static Mesh Halo { get { if (halo == null) halo = new QuadMesh { Size = Vector2.One, Material = Geo.Mat("halo") }; return halo; } }
    public override void _Ready()
    {
        TopLevel = true; mesh ??= Model(new Geo(), Vector3.Zero, 1.25f).Mesh();
        AddChild(new MeshInstance3D { Mesh = mesh, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off });
        AddChild(new MeshInstance3D { Mesh = Halo, Position = new(0, 0.35f, 0), Scale = Vector3.One * 1.5f, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off });
        GlobalPosition = Home; Visible = !Taken;
    }
    public void Take(Hero h) { Taken = true; to = h; fly = 0; }
    public void Draw(float dt, float time)
    {
        if (!Visible) return;
        if (!Taken) { GlobalTransform = new(new Basis(Vector3.Up, time * 0.9f + Seed), Home + Vector3.Up * (Mathf.Sin(time * 2.1f + Seed) * 0.09f)); return; }
        fly += dt * 2.8f; if (fly >= 1 || to == null) { Visible = false; return; }
        var end = to.Shown + Vector3.Up * 1.5f; float e = fly * fly;
        GlobalTransform = new(new Basis(Vector3.Up, fly * 9).Scaled(Vector3.One * (1 - e * 0.85f)), Home.Lerp(end, e) + Vector3.Up * Mathf.Sin(fly * Mathf.Pi) * 0.9f);
    }
}

/// <summary>A lamp house on a post. Bim's visit lights it and it is where he comes back to.</summary>
public partial class Lamp : Node3D
{
    public Vector3 Spawn; public float Yaw; public bool Lit; MeshInstance3D dark, bright, halo; OmniLight3D glow; float t;
    static Geo Model(bool lit)
    {
        var g = new Geo().Drum(Vector3.Zero, 0.34f, 0.16f, Pal.WoodDark, 14, 0.05f).Rod(new(0, 0.1f, 0), new(0, 1.5f, 0), 0.09f, Pal.Wood, 10);
        g.House(new(new Basis(Vector3.Up, 0), new(0, 1.5f, 0)), new(0.8f, 0.7f, 0.7f), Pal.Cream, Pal.Pine, lit); return g;
    }
    public override void _Ready()
    {
        AddChild(dark = Model(false).Node()); AddChild(bright = Model(true).Node());
        AddChild(halo = new MeshInstance3D { Mesh = Candle.Halo, Position = new(0, 1.9f, 0), Scale = Vector3.One * 3.6f, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off });
        AddChild(glow = new OmniLight3D { Position = new(0, 2.2f, 0.9f), LightColor = new("ffb860"), LightEnergy = 0, OmniRange = 7 });
        Set(Lit);
    }
    public void Set(bool on) { Lit = on; dark.Visible = !on; bright.Visible = halo.Visible = on; if (on) t = 1; }
    public void Draw(float dt) { t = Mathf.MoveToward(t, 0, dt * 1.8f); glow.LightEnergy = Mathf.MoveToward(glow.LightEnergy, Lit ? 1.5f : 0, dt * 3); Scale = Vector3.One * (1 + Mathf.Sin(t * Mathf.Pi) * 0.16f); glow.Visible = Lit; }
}

/// <summary>The great bell at the end of a level, asleep in its frame until Bim gets there.</summary>
public partial class Goal : Node3D
{
    readonly Node3D bell = new(); public bool Rung; float t; MeshInstance3D halo;
    public static Geo Bell(Geo g, Vector3 at, float s)
    {
        var k = g.T; g.T = g.T * new Transform3D(Basis.FromScale(Vector3.One * s), at);
        g.Mt(1).Lathe(Vector3.Zero, Pal.Brass, 32, 0.75f, -1.98f, 1.05f, -2.05f, 1.1f, -1.95f, 1.0f, -1.75f, 0.78f, -1.35f, 0.7f, -0.9f, 0.62f, -0.45f, 0.4f, -0.2f, 0.12f, -0.1f, 0, -0.1f);
        g.Lathe(Vector3.Zero, Pal.Brass.Lerp(Pal.Cream, 0.4f), 32, 0.83f, -1.45f, 0.86f, -1.4f, 0.8f, -1.3f, 0.77f, -1.3f);
        g.Mt().Lathe(Vector3.Zero, Pal.WoodDark, 24, 1.0f, -2.02f, 0.6f, -1f, 0, -0.6f).Mt(1).Ball(new(0, -2.05f, 0), Vector3.One * 0.24f, Pal.Brass, 14).Mt();
        g.T = k; return g;
    }
    public override void _Ready()
    {
        var g = new Geo();
        foreach (int s in new[] { -1, 1 })
        {
            g.Box(new(s * 1.9f, 1.9f, 0), new(0.42f, 3.8f, 0.42f), Pal.Berry, 0.08f).Box(new(s * 1.9f, 0.15f, 0), new(0.8f, 0.3f, 0.9f), Pal.Cream, 0.08f);
            g.Mt(1).Ball(new(s * 1.9f, 4.35f, 0), Vector3.One * 0.26f, Pal.Brass, 14).Mt();
        }
        g.Box(new(0, 3.95f, 0), new(4.9f, 0.4f, 0.5f), Pal.Cream, 0.1f);
        AddChild(g.Node());
        bell.Position = new(0, 3.7f, 0); bell.AddChild(Bell(new Geo(), Vector3.Zero, 1.1f).Node()); AddChild(bell);
        AddChild(halo = new MeshInstance3D { Mesh = Candle.Halo, Position = new(0, 2.4f, 0), Scale = Vector3.One * 0.01f, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off });
        AddChild(new OmniLight3D { Position = new(0, 3, 2), LightColor = new("ffb860"), LightEnergy = 1.4f, OmniRange = 9 });
    }
    public void Draw(float dt, float time)
    {
        if (Rung) t += dt;
        bell.Rotation = new(Rung ? Mathf.Sin(t * 5) * 0.55f * Mathf.Exp(-t * 0.25f) : Mathf.Sin(time * 1.2f) * 0.03f, 0, 0);
        if (Rung) halo.Scale = Vector3.One * Mathf.Min(10, 0.5f + t * 9);
    }
}
