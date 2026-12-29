using System;
using Godot;

namespace TvPlatformer;

/// <summary>Bim, a small brass handbell in boots. Run, jump, a second jump, and the chime.</summary>
public partial class Hero : CharacterBody3D
{
    public const float Speed = 6.6f, GravUp = 24, GravDown = 36, JumpV = 10.2f, DoubleV = 9.2f, CutV = 4.2f, MaxFall = 20,
        CoyoteTime = 0.12f, BufferTime = 0.14f, ChimeRadius = 7.5f, ChimeWait = 0.55f, HangTime = 0.34f;

    public Sfx Sound;
    public Level Level;
    public int Health = 3;
    public float Size = 1;              // only the title and the ending show him larger
    public bool Frozen;                 // won, or being put back
    public Vector2 Wish;                // where the player wants to go, in the world (x, z)
    public bool JumpHeld;
    public Vector3 Vel;
    public Vector3 Shown;               // the drawn position, between two physics steps
    public float Facing;
    public float Hurt;                  // seconds left of not being hurt again
    public bool Grounded { get; private set; }
    public bool DoubleReady { get; private set; }
    public bool ChimeReady => chimeWait <= 0 && (Grounded || hangReady);
    public Kin Ride { get; private set; }
    public event Action<float> Landed;

    float coyote, buffer, chimeWait, hang, airTime;
    bool hangReady, cut;
    Vector3 before;

    // kept, not made anew each frame: engine objects that pile up for the garbage collector can trip over the engine closing
    readonly PhysicsRayQueryParameters3D below = new() { CollisionMask = 1 };

    // the drawn part
    readonly Node3D look = new() { TopLevel = true }, body = new(), eyes = new();
    MeshInstance3D bootL, bootR, mittL, mittR, shell, blob, tail;
    ShaderMaterial shellMat, blobMat, skin;
    float stride, squash, ringT = 1, flip = 1, sway, blink = 2, clock, lastFacing;

    public override void _Ready()
    {
        CollisionLayer = 2; CollisionMask = 1; FloorSnapLength = 0.25f; FloorMaxAngle = Mathf.DegToRad(50);
        PlatformFloorLayers = 0; PlatformOnLeave = PlatformOnLeaveEnum.DoNothing; SafeMargin = 0.02f;
        AddChild(new CollisionShape3D { Shape = new CapsuleShape3D { Radius = 0.36f, Height = 1.15f }, Position = new(0, 0.575f, 0) });
        (bootL, bootR, mittL, mittR, tail) = Make(look);
        AddChild(look);
        look.AddChild(new OmniLight3D { Position = new(0, 1.7f, 0.2f), LightColor = new Color("ffd9a0"), LightEnergy = 0.7f, OmniRange = 5.5f, ShadowEnabled = false });
        shellMat = Geo.Mat("wave");
        shell = new MeshInstance3D { Mesh = new SphereMesh { Radius = 1, Height = 2, RadialSegments = 48, Rings = 24, Material = shellMat }, TopLevel = true, Visible = false, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
        AddChild(shell);
        blobMat = Geo.Mat("shadow");
        blob = new MeshInstance3D { Mesh = new PlaneMesh { Size = Vector2.One, Material = blobMat }, TopLevel = true, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
        AddChild(blob);
    }

    /// <summary>Models Bim.</summary>
    (MeshInstance3D, MeshInstance3D, MeshInstance3D, MeshInstance3D, MeshInstance3D) Make(Node3D root)
    {
        root.AddChild(body);
        skin = (ShaderMaterial)Geo.Toy.Duplicate();
        var g = new Geo();
        g.Mt(1).Lathe(Vector3.Zero, Pal.Brass, 28, 0.30f, 0.24f, 0.43f, 0.2f, 0.47f, 0.24f, 0.45f, 0.31f, 0.385f, 0.42f, 0.345f, 0.6f, 0.32f, 0.78f, 0.24f, 0.93f, 0.1f, 1.0f, 0, 1.0f);
        g.Lathe(Vector3.Zero, Pal.Brass.Lerp(Pal.Cream, 0.4f), 28, 0.452f, 0.30f, 0.462f, 0.315f, 0.44f, 0.345f, 0.42f, 0.35f);
        g.Mt().Lathe(Vector3.Zero, Pal.WoodDark, 20, 0.42f, 0.21f, 0.3f, 0.5f, 0, 0.6f);
        // the wooden handle, worn like a topknot
        g.Lathe(Vector3.Zero, 14, i => i < 2 ? Pal.WoodDark : Pal.Berry, 0.09f, 0.98f, 0.07f, 1.05f, 0.075f, 1.09f, 0.15f, 1.15f, 0.165f, 1.24f, 0.12f, 1.32f, 0, 1.35f);
        // scarf
        g.At(new Transform3D(new Basis(Vector3.Right, Mathf.Pi / 2), Vector3.Zero));
        g.Arc(new Vector3(0, 0, -0.52f), 0.37f, 0.075f, 0, Mathf.Tau, Pal.Berry, 24, 8);
        g.At(Transform3D.Identity);
        // cheeks and mouth
        g.Ball(new(-0.2f, 0.66f, -0.285f), new(0.055f, 0.035f, 0.03f), Pal.Berry.Lerp(Pal.Brass, 0.35f), 10).Ball(new(0.2f, 0.66f, -0.285f), new(0.055f, 0.035f, 0.03f), Pal.Berry.Lerp(Pal.Brass, 0.35f), 10);
        g.At(new Transform3D(Basis.Identity, new(0, 0.70f, -0.345f))).Arc(Vector3.Zero, 0.055f, 0.013f, Mathf.Pi * 1.12f, Mathf.Pi * 1.88f, Pal.Ink, 8, 6);
        body.AddChild(g.Node(skin));
        var e = new Geo();
        foreach (int s in new[] { -1, 1 })
            e.Mt().Ball(new(s * 0.115f, 0, 0), new(0.052f, 0.082f, 0.03f), Pal.Ink, 12).Mt(0, 0.8f).Ball(new(s * 0.115f + 0.016f, 0.032f, -0.026f), Vector3.One * 0.017f, Pal.Snow, 8);
        eyes.Position = new(0, 0.775f, -0.315f); eyes.AddChild(e.Node(null, false)); body.AddChild(eyes);
        MeshInstance3D Boot(int s)
        {
            var b = new Geo().Ball(new(0, 0.1f, -0.05f), new(0.125f, 0.1f, 0.19f), Pal.Pine, 12).Drum(new(0, 0.08f, 0.03f), 0.1f, 0.16f, Pal.Pine, 12, 0.03f)
                .Drum(new(0, 0.21f, 0.03f), 0.115f, 0.06f, Pal.Cream, 12, 0.02f).Box(new(0, 0.025f, -0.04f), new(0.24f, 0.05f, 0.36f), Pal.WoodDark, 0.02f).Node(skin);
            b.Position = new(s * 0.17f, 0, 0); root.AddChild(b); return b;
        }
        MeshInstance3D Mitt(int s)
        {
            var b = new Geo().Ball(Vector3.Zero, new(0.09f, 0.1f, 0.1f), Pal.Berry, 12).Ball(new(-s * 0.02f, 0.03f, -0.08f), Vector3.One * 0.045f, Pal.Berry, 8).Drum(new(0, 0.07f, 0), 0.075f, 0.05f, Pal.Cream, 10, 0.015f).Node(skin);
            b.Position = new(s * 0.52f, 0.45f, 0); root.AddChild(b); return b;
        }
        var bl = Boot(-1); var br = Boot(1); var ml = Mitt(-1); var mr = Mitt(1);
        var t = new Geo().Box(new(0, -0.17f, 0), new(0.15f, 0.34f, 0.05f), Pal.Berry, 0.02f).Box(new(0, -0.32f, 0), new(0.155f, 0.05f, 0.055f), Pal.Cream, 0.01f).Node(skin);
        t.Position = new(0.13f, 0.53f, 0.40f); body.AddChild(t);
        return (bl, br, ml, mr, t);
    }

    public void Place(Vector3 at, float yaw)
    {
        GlobalPosition = before = Shown = at; Vel = Velocity = Vector3.Zero; Facing = lastFacing = yaw; Ride = null; Grounded = true; coyote = 0; buffer = 0; hang = 0; airTime = 0;
        DoubleReady = hangReady = true; Frozen = false; flip = 1;
    }

    public void PressJump() => buffer = BufferTime;

    public bool Chime()
    {
        if (Frozen || !ChimeReady) return false;
        chimeWait = ChimeWait; ringT = 0; sway = 1;
        if (!Grounded) { hangReady = false; hang = HangTime; Vel.Y = Mathf.Max(Vel.Y, 2.4f); cut = true; }
        shell.GlobalPosition = GlobalPosition + Vector3.Up * 0.6f;
        Sound?.Play("special", (float)GD.RandRange(0.97, 1.04));
        Level?.Ring(GlobalPosition + Vector3.Up * 0.5f, ChimeRadius);
        return true;
    }

    public void Bounce(float v) { Vel.Y = v; cut = true; DoubleReady = hangReady = true; Grounded = false; coyote = 0; Ride = null; squash = -0.25f; }

    public void Knock(Vector3 from)
    {
        var d = GlobalPosition - from; d.Y = 0; d = d.LengthSquared() < 0.01f ? Vector3.Back : d.Normalized();
        Vel = d * 7 + Vector3.Up * 7; cut = true; coyote = 0; Hurt = 1.6f; sway = 1; Grounded = false; Ride = null;
    }

    public void Step(float dt)
    {
        before = GlobalPosition;
        if (Hurt > 0) Hurt -= dt;
        chimeWait -= dt; buffer -= dt; coyote -= dt; hang -= dt;
        if (Frozen) { Vel = new(0, Grounded ? 0 : Mathf.Max(Vel.Y - GravDown * dt, -MaxFall), 0); Wish = Vector2.Zero; buffer = 0; }

        if (Grounded && Ride != null && IsInstanceValid(Ride))   // go along with what we stand on
        {
            GlobalPosition = Ride.Carry(GlobalPosition); Facing += Ride.YawStep;
        }

        var hv = new Vector2(Vel.X, Vel.Z);
        float stun = Hurt > 1.25f ? 0.15f : 1;
        float rate = (Wish == Vector2.Zero ? (Grounded ? 48 : 14) : (Grounded ? 62 : 34)) * stun;
        hv = hv.MoveToward(Wish * Speed, rate * dt);
        Vel.X = hv.X; Vel.Z = hv.Y;
        if (Wish.LengthSquared() > 0.02f) Facing = Mathf.LerpAngle(Facing, Mathf.Atan2(-Wish.X, -Wish.Y), 1 - Mathf.Exp(-16 * dt));

        if (Grounded) { coyote = CoyoteTime; DoubleReady = hangReady = true; }
        else
        {
            float g = Vel.Y > 0 ? GravUp : GravDown;
            if (hang > 0) g *= 0.22f;
            Vel.Y = Mathf.Max(Vel.Y - g * dt, -MaxFall);
            if (!cut && !JumpHeld && Vel.Y > CutV) { Vel.Y = CutV; cut = true; }
        }
        if (buffer > 0 && !Frozen)
        {
            if (coyote > 0) { Vel.Y = JumpV; Leave(); Sound?.Play("jump", (float)GD.RandRange(0.96, 1.05)); squash = -0.22f; }
            else if (DoubleReady) { Vel.Y = DoubleV; Leave(); DoubleReady = false; flip = 0; Sound?.Play("double_jump"); squash = -0.2f; }
        }

        float fall = Vel.Y; bool was = Grounded;
        if (Grounded) Vel.Y = -1f;
        Velocity = Vel; UpDirection = Vector3.Up;
        MoveAndSlide();
        bool up = Vel.Y > 0.1f;
        Vel = Velocity;
        Grounded = IsOnFloor() && !up;
        if (Grounded)
        {
            using var hit = MoveAndCollide(Vector3.Down * 0.2f, true, 0.02f);
            Ride = hit?.GetCollider() as Kin;
            Vel.Y = 0;
            if (!was) { if (fall < -5) { squash = Mathf.Clamp(-fall * 0.02f, 0.1f, 0.34f); if (airTime > 0.25f) Sound?.Play("land", 1, Mathf.Clamp(-fall / 16, 0.4f, 1)); Landed?.Invoke(fall); } flip = 1; }
            airTime = 0; cut = false;
            Ride?.Stood();
        }
        else { airTime += dt; Ride = null; }
    }
    void Leave() { buffer = 0; coyote = 0; Grounded = false; Ride = null; cut = false; }

    public void Draw(float dt, float frac)
    {
        clock += dt;
        Shown = before.Lerp(GlobalPosition, frac);
        float pace = new Vector2(Vel.X, Vel.Z).Length() / Speed;
        stride += dt * (5 + pace * 13) * (pace > 0.05f ? 1 : 0);
        squash = Mathf.Lerp(squash, 0, 1 - Mathf.Exp(-11 * dt)); sway = Mathf.MoveToward(sway, 0, dt * 1.7f); flip = Mathf.MoveToward(flip, 1, dt * 2.6f); ringT = Mathf.MoveToward(ringT, 1, dt * 1.9f);
        float turn = Mathf.AngleDifference(lastFacing, Facing); lastFacing = Mathf.LerpAngle(lastFacing, Facing, 1 - Mathf.Exp(-9 * dt));

        look.GlobalTransform = new Transform3D(new Basis(Vector3.Up, Facing).Scaled(Vector3.One * Size), Shown);
        float bob = Grounded ? Mathf.Abs(Mathf.Sin(stride)) * 0.07f * pace : 0, idle = Grounded && pace < 0.05f ? Mathf.Sin(clock * 2.4f) * 0.012f : 0;
        body.Scale = new Vector3(1 + squash * 0.7f, 1 - squash + idle, 1 + squash * 0.7f);
        var spin = new Basis(Vector3.Right, -Mathf.Tau * Mathf.SmoothStep(0, 1, flip));
        var lean = new Basis(Vector3.Right, -pace * 0.16f + (Grounded ? 0 : Mathf.Clamp(Vel.Y * 0.012f, -0.15f, 0.15f))) * new Basis(Vector3.Back, turn * 0.35f + Mathf.Sin(clock * 34) * 0.32f * sway + Mathf.Sin(stride) * 0.09f * pace);
        var mid = new Vector3(0, 0.6f, 0);
        body.Basis = (spin * lean).Scaled(Vector3.One) * Basis.FromScale(body.Scale);
        body.Position = mid - body.Basis * mid + new Vector3(0, bob, 0);
        float lift = Grounded ? 0 : 1;
        Limb(bootL, -1, stride, pace, lift, spin); Limb(bootR, 1, stride + Mathf.Pi, pace, lift, spin);
        float arm = Mathf.Sin(stride) * 0.2f * pace, open = lift * 0.16f + sway * 0.1f;
        mittL.Position = spin * (new Vector3(-0.5f - open * 0.5f, 0.45f + open * 1.5f + bob, -arm) - mid) + mid; mittR.Position = spin * (new Vector3(0.5f + open * 0.5f, 0.45f + open * 1.5f + bob, arm) - mid) + mid;
        tail.Rotation = new(0.12f + pace * 0.9f + Mathf.Sin(clock * 7) * 0.12f * pace + (Grounded ? 0 : Mathf.Clamp(-Vel.Y * 0.08f, -0.2f, 1.2f)), 0, Mathf.Sin(clock * 3) * 0.08f);
        blink -= dt; if (blink < -0.13f) blink = (float)GD.RandRange(1.6, 4.5);
        eyes.Scale = new(1, blink < 0 || Hurt > 1.0f ? 0.12f : 1, 1);
        // hurt: a slow fade towards pale and back, about two a second (never a flicker)
        float pale = Hurt > 0 ? 0.5f - 0.5f * Mathf.Cos(clock * 11) : 0;
        skin.SetShaderParameter("lift", pale * 0.9f);

        shell.Visible = ringT < 1;
        if (shell.Visible) { shell.Scale = Vector3.One * Size * Mathf.Lerp(0.6f, ChimeRadius, 1 - (1 - ringT) * (1 - ringT)); shellMat.SetShaderParameter("t", ringT); }

        // the landing marker
        below.From = Shown + Vector3.Up * 0.5f; below.To = Shown + Vector3.Down * 40;
        using var hit = GetWorld3D().DirectSpaceState.IntersectRay(below);
        blob.Visible = hit.Count > 0;
        if (blob.Visible)
        {
            var p = (Vector3)hit["position"]; var nn = (Vector3)hit["normal"]; float high = Mathf.Max(0, Shown.Y - p.Y);
            if (nn.Y < 0.5f) nn = Vector3.Up;
            float s = 1.25f * Size + Mathf.Min(high, 6) * 0.07f;
            var x = nn.Cross(Vector3.Forward).Normalized();
            blob.GlobalTransform = new Transform3D(new Basis(x * s, nn, x.Cross(nn) * s), p + nn * 0.055f);
            blobMat.SetShaderParameter("strength", Mathf.Clamp(0.72f - high * 0.03f, 0.4f, 0.72f)); blobMat.SetShaderParameter("ring", Mathf.Clamp(high * 1.2f - 0.2f, 0, 0.95f));
        }
    }

    static void Limb(MeshInstance3D m, int s, float phase, float pace, float lift, Basis spin)
    {
        float c = Mathf.Cos(phase), u = Mathf.Max(0, Mathf.Sin(phase));
        var p = new Vector3(s * 0.17f, u * 0.16f * pace + lift * (0.06f + 0.05f * s), -c * 0.24f * pace * (1 - lift) + lift * s * 0.1f);
        var mid = new Vector3(0, 0.6f, 0);
        m.Position = spin * (p - mid) + mid;
        m.Basis = spin * new Basis(Vector3.Right, -u * 0.6f * pace + lift * 0.35f);
    }

    /// <summary>For scenes where Bim only stands about.</summary>
    public void Pose(float dt, Vector3 at, float yaw, bool ring)
    {
        GlobalPosition = before = at; Facing = yaw; Vel = Vector3.Zero; Grounded = true;
        if (ring) { ringT = 0; sway = 1; shell.GlobalPosition = at + Vector3.Up * 0.6f; }
        Draw(dt, 1);
    }
}
