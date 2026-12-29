using Godot;

namespace TvPlatformer;

/// <summary>Follows Bim, turns with the mouse or the right stick, swings gently round to the way ahead when left alone, and never enters a wall.</summary>
public partial class FollowCam : Camera3D
{
    public float Yaw, Pitch = -0.36f;
    public Hero Hero;
    public float Wanted = 7.6f;
    public float Idle = 99;          // seconds since the player last turned it
    float dist = 7.6f;
    Vector3 focus;
    readonly PhysicsShapeQueryParameters3D sweep = new() { Shape = new SphereShape3D { Radius = 0.32f }, CollisionMask = 1 };

    public override void _Ready() { Fov = 62; Near = 0.08f; Far = 260; }

    public void Turn(Vector2 by)
    {
        if (by == Vector2.Zero) return;
        Yaw -= by.X; Pitch = Mathf.Clamp(Pitch - by.Y, -1.15f, 0.25f); Idle = 0;
    }

    public void Cut(float yaw) { Yaw = yaw; Pitch = -0.36f; Idle = 99; dist = Wanted; focus = Hero.Shown + Vector3.Up * 1.25f; Look(0); }

    public void Step(float dt, float ahead)
    {
        Idle += dt;
        float pace = new Vector2(Hero.Vel.X, Hero.Vel.Z).Length() / Hero.Speed;
        if (Idle > 1.8f && pace > 0.2f)
        {
            float k = 1 - Mathf.Exp(-1.5f * pace * Mathf.Min(1, (Idle - 1.8f)) * dt);
            Yaw = Mathf.LerpAngle(Yaw, ahead, k); Pitch = Mathf.Lerp(Pitch, -0.36f, k);
        }
        var to = Hero.Shown + Vector3.Up * 1.25f;
        // steady over jumps: up and down follows slowly unless Bim gets far away
        float gap = Mathf.Abs(to.Y - focus.Y), ky = 1 - Mathf.Exp(-(Hero.Grounded ? 7 : gap > 1.6f ? 9 : 2.2f) * dt), kx = 1 - Mathf.Exp(-18 * dt);
        focus = new(Mathf.Lerp(focus.X, to.X, kx), Mathf.Lerp(focus.Y, to.Y, ky), Mathf.Lerp(focus.Z, to.Z, kx));
        Look(dt);
    }

    void Look(float dt)
    {
        var dir = new Basis(Vector3.Up, Yaw) * new Basis(Vector3.Right, Pitch) * Vector3.Back;
        var from = Hero.Shown + Vector3.Up * 0.95f; var want = focus + dir * Wanted;
        sweep.Transform = new(Basis.Identity, from); sweep.Motion = want - from;
        float free = GetWorld3D().DirectSpaceState.CastMotion(sweep)[0] * Wanted;
        dist = free < dist ? free : Mathf.Lerp(dist, free, 1 - Mathf.Exp(-3.5f * dt));
        var at = from + (want - from) * (dist / Wanted);
        GlobalPosition = at;
        var aim = focus + Vector3.Up * 0.35f;
        if (at.DistanceSquaredTo(aim) > 0.04f) LookAt(aim, Mathf.Abs((aim - at).Normalized().Y) > 0.99f ? Vector3.Forward : Vector3.Up);
    }
}
