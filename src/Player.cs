using Godot;
using System.Collections.Generic;

namespace ChristmasHouse;

/// <summary>First person: WASD, mouse, shift to hurry, space to jump, ctrl to crouch, E to use. The same on a controller.</summary>
public partial class Player : CharacterBody3D
{
    public const float Eye = 1.7f, Radius = .27f, Height = 1.8f, Crouched = 1f, Crawling = .56f, Step = .32f, Jump = .45f;
    const float Gravity = 12, FloorAngle = 50;
    public Camera3D Cam;
    public bool Frozen;
    public float Sensitivity = 1;
    public float Yaw, Pitch;
    public Usable Seen;
    public string Ground = "wood";
    /// <summary>How tall the player is right now: standing, crouched, or down on hands and knees under a table.</summary>
    public float Tall => _shape.Height;
    public bool Low => _shape.Height < Height - .05f;
    CapsuleShape3D _shape;
    CollisionShape3D _body;
    RayCast3D _ray;
    float _stride, _bob, _dip, _dipSpeed, _fall;
    double _coyote, _wish;
    bool _air;
    Vector3 _last, _lag;                 // _lag: a step up happens at once, the eyes follow softly
    readonly List<Vector3> _free = new();
    readonly RandomNumberGenerator _rng = new();

    public override void _Ready()
    {
        CollisionLayer = 4;
        CollisionMask = Usable.Solid;
        FloorMaxAngle = Mathf.DegToRad(FloorAngle);
        FloorSnapLength = .35f;
        AddChild(_body = new CollisionShape3D { Shape = _shape = new CapsuleShape3D { Radius = Radius, Height = Height }, Position = Vector3.Up * Height / 2 });
        // The camera moves every frame by itself, so looking around is never a physics tick late.
        AddChild(Cam = new Camera3D { Fov = 62, Near = .04f, Far = 300, TopLevel = true, PhysicsInterpolationMode = PhysicsInterpolationModeEnum.Off,
            Attributes = new CameraAttributesPractical { DofBlurFarEnabled = true, DofBlurFarDistance = 9, DofBlurFarTransition = 25, DofBlurNearEnabled = true, DofBlurNearDistance = .45f, DofBlurNearTransition = .4f, DofBlurAmount = .045f } });
        _ray = new RayCast3D { TargetPosition = Vector3.Forward * 2.9f, CollisionMask = Usable.Solid | Usable.UseLayer, CollideWithAreas = true, PhysicsInterpolationMode = PhysicsInterpolationModeEnum.Off };
        Cam.AddChild(_ray);
        Cam.MakeCurrent();
    }

    float EyeNow => _shape.Height - .1f;

    public Vector3 EyePoint => GetGlobalTransformInterpolated().Origin + _lag + Vector3.Up * (EyeNow + _dip + Mathf.Sin(_bob * Mathf.Pi) * .018f);

    public void Teleport(Vector3 at, float yaw)
    {
        SetTall(Height);
        GlobalPosition = at;
        if (!Fits(at, Height)) GlobalPosition = FreeNear(at);
        Velocity = _lag = Vector3.Zero;
        _dip = _dipSpeed = 0;
        _air = false;
        Yaw = yaw;
        Pitch = 0;
        ResetPhysicsInterpolation();
        _last = GlobalPosition;
    }

    // ------------------------------------------------------------ room for the body
    void SetTall(float h)
    {
        _shape.Height = h;
        _body.Position = Vector3.Up * h / 2;
    }

    /// <summary>Is there room for somebody this tall, with the feet here?</summary>
    public bool Fits(Vector3 feet, float tall, float wider = -.01f)
    {
        var q = new PhysicsShapeQueryParameters3D { Shape = new CapsuleShape3D { Radius = Radius + wider, Height = tall - .02f }, CollisionMask = Usable.Solid, Exclude = new() { GetRid() } };
        // The feet are round: on a stair or a slope they stand higher than the ground under their middle, so the lowest bit doesn't count.
        q.Transform = new Transform3D(Basis.Identity, feet + Vector3.Up * (tall / 2 + .03f));
        return GetWorld3D().DirectSpaceState.IntersectShape(q, 1).Count == 0;
    }

    /// <summary>The nearest spot with floor under it and room to stand.</summary>
    public Vector3 FreeNear(Vector3 at)
    {
        var space = GetWorld3D().DirectSpaceState;
        for (float r = .1f; r < 2.5f; r += .1f)
            for (int i = 0; i < 16; i++)
            {
                var p = at + new Vector3(Mathf.Cos(i * Mathf.Pi / 8), 0, Mathf.Sin(i * Mathf.Pi / 8)) * r;
                var hit = space.IntersectRay(PhysicsRayQueryParameters3D.Create(p + Vector3.Up * .4f, p + Vector3.Down * .6f, Usable.Solid));
                if (hit.Count == 0 || hit["normal"].AsVector3().Y < .8f) continue;
                var f = hit["position"].AsVector3();
                if (space.IntersectRay(PhysicsRayQueryParameters3D.Create(at + Vector3.Up, f + Vector3.Up, Usable.Solid)).Count > 0) continue;       // not through a wall
                if (Fits(f, Height, .02f)) return f + Vector3.Up * .02f;
            }
        return at;
    }

    /// <summary>Back to where there was room last, and with every further press a bit further back. False: nowhere left.</summary>
    public bool Unstick()
    {
        while (_free.Count > 0)
        {
            var p = _free[^1];
            _free.RemoveAt(_free.Count - 1);
            if (p.DistanceTo(GlobalPosition) < .7f || !Fits(p, Height, .03f)) continue;
            Teleport(p, Yaw);
            return true;
        }
        return false;
    }

    void Remember()
    {
        if (Low || !IsOnFloor() || _free.Count > 0 && _free[^1].DistanceTo(GlobalPosition) < .8f || !Fits(GlobalPosition, Height, .12f)) return;
        _free.Add(GlobalPosition + Vector3.Up * .02f);
        if (_free.Count > 60) _free.RemoveAt(0);
    }

    // ------------------------------------------------------------ looking
    public override void _UnhandledInput(InputEvent e)
    {
        if (Frozen) return;
        if (e is InputEventMouseMotion m && Input.MouseMode == Input.MouseModeEnum.Captured) Turn(m.ScreenRelative * .0022f);
        if (e.IsActionPressed("house_use") && Seen != null) Seen.Do();
        if (e.IsActionPressed("house_jump")) _wish = .12;
    }

    void Turn(Vector2 by)
    {
        Yaw -= by.X * Sensitivity;
        Pitch = Mathf.Clamp(Pitch - by.Y * Sensitivity, -1.45f, 1.45f);
    }

    public override void _Process(double delta)
    {
        if (Frozen) return;
        float d = (float)delta;
        var stick = Input.GetVector("house_look_left", "house_look_right", "house_look_up", "house_look_down");
        Turn(stick * stick.Length() * 2.8f * d);
        _lag *= Mathf.Exp(-14 * d);
        _dipSpeed += (-_dip * 190 - _dipSpeed * 20) * Mathf.Min(d, .03f);          // the knees give way and come back
        _dip += _dipSpeed * Mathf.Min(d, .03f);
        Cam.GlobalTransform = new Transform3D(Basis.FromEuler(new Vector3(Pitch, Yaw, 0)), EyePoint);
    }

    /// <summary>Outside everything is far away and the eye sees all of it sharp.</summary>
    public void Outside(bool yes)
    {
        var a = (CameraAttributesPractical)Cam.Attributes;
        if (a.DofBlurFarEnabled == yes) a.DofBlurFarEnabled = !yes;
    }

    // ------------------------------------------------------------ moving
    /// <summary>Down while the key is held, lower still where even that is too tall, and up again only where there is room.</summary>
    void Posture(Vector3 want, float d)
    {
        bool down = Input.IsActionPressed("house_crouch");
        float to = down ? Crouched : Height;
        var here = GlobalPosition;
        if (down)
        {
            var ahead = here + want.Normalized() * .3f;
            if (!Fits(here, Crouched) || want != Vector3.Zero && !Fits(ahead, Crouched) && Fits(ahead, Crawling)) to = Crawling;
        }
        float h = _shape.Height, next = Mathf.MoveToward(h, to, d * (to < h ? 5.5f : 4.2f));
        if (next > h && !Fits(here, Mathf.Min(Height, next + .03f))) return;            // something is in the way above
        if (next != h) SetTall(next);
    }

    /// <summary>Small edges are taken without a jump: up, a bit forward, down onto the edge.</summary>
    void StepUp(Vector3 want, float d)
    {
        if (want.LengthSquared() < .04f) return;
        var dir = want.Normalized();
        var from = GlobalTransform;
        var hit = new KinematicCollision3D();
        if (!TestMove(from, dir * Mathf.Max(want.Length() * d, .02f), hit) || hit.GetNormal().Y > Mathf.Cos(FloorMaxAngle)) return;
        float up = _air ? .26f : Step;          // knees up: a jump reaches a bed
        if (TestMove(from, Vector3.Up * up, hit)) up = hit.GetTravel().Y;
        if (up < .02f) return;
        from.Origin += Vector3.Up * up;
        if (TestMove(from, dir * .13f)) return;
        from.Origin += dir * .13f;
        if (!TestMove(from, Vector3.Down * up, hit)) return;
        from.Origin += hit.GetTravel();
        float rise = from.Origin.Y - GlobalPosition.Y;
        var ground = GetWorld3D().DirectSpaceState.IntersectRay(PhysicsRayQueryParameters3D.Create(from.Origin + dir * .16f + Vector3.Up * .2f, from.Origin + dir * .16f + Vector3.Down * .3f, Usable.Solid));
        if (rise < .008f || ground.Count == 0 || ground["normal"].AsVector3().Y < Mathf.Cos(FloorMaxAngle)) return;
        _lag += GlobalPosition - from.Origin;
        GlobalPosition = from.Origin;
        ResetPhysicsInterpolation();
        _air = false;
    }

    public override void _PhysicsProcess(double delta)
    {
        float d = (float)delta;
        if (Frozen) { Seen = null; Velocity = Vector3.Zero; _wish = 0; return; }
        var i = Input.GetVector("house_left", "house_right", "house_forward", "house_back");
        float small = Mathf.InverseLerp(Crawling, Height, _shape.Height);
        float speed = Low ? Mathf.Lerp(.9f, 1.6f, Mathf.Clamp(small * 2.8f, 0, 1)) : Input.IsActionPressed("house_run") ? 4.4f : 2.6f;
        var want = new Basis(Vector3.Up, Yaw) * new Vector3(i.X, 0, i.Y) * speed;
        Posture(want, d);
        bool floor = IsOnFloor();
        _coyote = floor ? .1 : _coyote - delta;
        _wish -= delta;
        var v = Velocity;
        var flat = new Vector3(v.X, 0, v.Z).MoveToward(want, (floor ? 22 : 9) * d);
        v = new Vector3(flat.X, floor ? Mathf.Min(v.Y, 0) : v.Y - Gravity * d, flat.Z);
        FloorSnapLength = .35f;
        if (_wish > 0 && _coyote > 0 && _shape.Height > Crouched - .05f)
        {
            v.Y = Mathf.Sqrt(2 * Gravity * Jump);
            _wish = _coyote = 0;
            _dipSpeed -= .35f;
            _air = true;
            floor = false;
            FloorSnapLength = 0;
            Foot(-16, .9f);
        }
        else if (_air && v.Y > 0) FloorSnapLength = 0;
        if (floor || v.Y < 1.2f) StepUp(want, d);
        Velocity = v;
        _fall = Mathf.Min(_fall, v.Y);
        MoveAndSlide();
        if (IsOnFloor())
        {
            if (_fall < -2)                     // landed
            {
                _dipSpeed -= Mathf.Min(1.9f, -_fall * .32f);
                Foot(Mathf.Clamp(-14 - _fall * 1.2f, -13, -5), .82f);
            }
            _fall = 0;
            if (Velocity.Y <= .01f) _air = false;
        }
        float moved = new Vector2(GlobalPosition.X - _last.X, GlobalPosition.Z - _last.Z).Length();
        _last = GlobalPosition;
        if (IsOnFloor() && moved > .004f)
        {
            _stride += moved;
            _bob += moved / .75f;
            if (_stride > (Low ? .55f : .75f)) { _stride = 0; Foot(Low ? -23 : Ground == "snow" ? -9 : -13, _rng.RandfRange(.93f, 1.07f)); }
        }
        Remember();
        _ray.ForceRaycastUpdate();
        Seen = Usable.Of(_ray.GetCollider());
    }

    void Foot(float loud, float pitch) => Sfx.Once(GetParent<Node3D>(), $"step_{Ground}_{_rng.RandiRange(1, Ground is "carpet" or "stone" ? 2 : 3)}", GlobalPosition, loud, pitch);
}
