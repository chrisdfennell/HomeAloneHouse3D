using Godot;
using System.Linq;
using System.Threading.Tasks;

namespace ChristmasHouse;

/// <summary>Puts the evening together: house, player, menus, the two screens and what changes afterwards.</summary>
public partial class Main : Node3D
{
    public static Main I;
    public House House;
    public Player Player;
    public Hud Hud;
    public GameScreen Tv, Pc, Current;
    public bool Seated, Moving, Chuting, Uneasy;
    public bool Testing;
    public int Cookies = 3;
    AudioStreamPlayer _wind, _room, _cellar, _ui;
    Node3D _handset;
    AudioStreamPlayer3D _line;
    float _volume = .8f;
    const string Settings = "user://settings.cfg";

    public bool Busy => Current != null || Moving || Seated || Chuting;
    public float Volume { get => _volume; set { _volume = value; AudioServer.SetBusVolumeDb(0, Mathf.LinearToDb(Mathf.Max(value, .0001f))); } }

    public override void _Ready()
    {
        I = this;
        var args = OS.GetCmdlineUserArgs();
        Testing = args.Any(a => a.StartsWith("--test") || a.StartsWith("--shots"));
        Keys();
        ProcessMode = ProcessModeEnum.Always;
        AddChild(House = new House { ProcessMode = ProcessModeEnum.Pausable });
        AddChild(Player = new Player { ProcessMode = ProcessModeEnum.Pausable });
        Player.Teleport(House.Places["Mark_Start"] + Vector3.Up * .1f, 0);
        LoadSettings();
        AddChild(Hud = new Hud());
        _wind = Sfx.Flat(this, "wind_loop", true, -60, true);
        _room = Sfx.Flat(this, "room_loop", true, -60, true);
        _cellar = Sfx.Flat(this, "basement_loop", true, -60, true);
        _ui = Sfx.Flat(this, "menu_ok", false, -10);

        Tv = MakeScreen("tv", "Play the game on the TV", "res://games/platformer/Platformer.tscn", "tv", .16f, new Vector3(-8.38f, 1.1f, -4.75f), new Vector3(-7.0f, 0, -5.0f));
        Pc = MakeScreen("pc", "Use the old computer", "res://games/horror/Horror.tscn", "pc", .8f, new Vector3(8.95f, -1.32f, -7.2f), new Vector3(8.5f, -2.55f, -6.2f));
        SmallThings();
        if (Testing) { GetWindow().Mode = Window.ModeEnum.Windowed; AddChild(new SelfTest()); }
        else
        {
            GetWindow().Mode = Window.ModeEnum.Maximized;
            Input.MouseMode = Input.MouseModeEnum.Captured;
        }
        Welcome();
    }

    /// <summary>What each key and each button of a controller does in the house. The games on the screens have their own.</summary>
    static void Keys()
    {
        void Add(string name, params InputEvent[] events)
        {
            InputMap.AddAction(name, .2f);
            foreach (var e in events) InputMap.ActionAddEvent(name, e);
        }
        static InputEvent K(Key k) => new InputEventKey { PhysicalKeycode = k };
        static InputEvent B(JoyButton b) => new InputEventJoypadButton { ButtonIndex = b, Device = -1 };
        static InputEvent A(JoyAxis a, float way) => new InputEventJoypadMotion { Axis = a, AxisValue = way, Device = -1 };
        Add("house_forward", K(Key.W), K(Key.Up), A(JoyAxis.LeftY, -1));
        Add("house_back", K(Key.S), K(Key.Down), A(JoyAxis.LeftY, 1));
        Add("house_left", K(Key.A), K(Key.Left), A(JoyAxis.LeftX, -1));
        Add("house_right", K(Key.D), K(Key.Right), A(JoyAxis.LeftX, 1));
        Add("house_look_up", A(JoyAxis.RightY, -1));
        Add("house_look_down", A(JoyAxis.RightY, 1));
        Add("house_look_left", A(JoyAxis.RightX, -1));
        Add("house_look_right", A(JoyAxis.RightX, 1));
        Add("house_run", K(Key.Shift), B(JoyButton.LeftStick), B(JoyButton.LeftShoulder));
        Add("house_use", K(Key.E), B(JoyButton.X));
        Add("house_jump", K(Key.Space), B(JoyButton.A));
        Add("house_crouch", K(Key.Ctrl), K(Key.C), B(JoyButton.B), B(JoyButton.RightStick));
        Add("house_pause", K(Key.Escape), B(JoyButton.Start));
    }

    /// <summary>The curtain stays down until the house is ready.</summary>
    async void Welcome()
    {
        while (!House.Finished) await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);
        Hud.Fade(false, 2f);
        Hud.Say("Christmas Eve. Everybody is still at the neighbors', and the door is open.", 6);
        Hud.Keys(14);
    }

    GameScreen MakeScreen(string id, string label, string scene, string sound, float wear, Vector3 seat, Vector3 stand)
    {
        var holder = House.Props[id];
        var mesh = holder.FindChild("Screen", true, false) as MeshInstance3D;
        var s = new GameScreen { Title = label, ScenePath = scene, Screen = mesh, OnSound = sound + "_on", OffSound = sound + "_off", Wear = wear, Seat = seat, StandAt = stand, ProcessMode = ProcessModeEnum.Pausable };
        AddChild(s);
        var a = mesh.GetAabb();
        Usable.Box(mesh, a.GetCenter() + new Vector3(0, 0, .03f), new Vector3(a.Size.X * 1.25f, a.Size.Y * 1.35f, .16f), () => label, () => EnterScreen(s));
        return s;
    }

    void SmallThings()
    {
        if (House.Props.TryGetValue("phone", out var phone))
        {
            _handset = phone.FindChild("Handset", true, false) as Node3D;
            _line = Sfx.At(House, "horror/whisper", phone.GlobalPosition + Vector3.Up * .1f, false, -16, 4);
            Usable.Box(phone, new Vector3(0, .1f, 0), new Vector3(.34f, .26f, .34f), () => Uneasy ? "Put the receiver back" : "Pick up the telephone", UsePhone);
        }
        if (House.Props.TryGetValue("music", out var music)) Usable.Box(music, new Vector3(0, .13f, 0), new Vector3(.34f, .32f, .3f), () => House.MusicOn ? "Stop the music box" : "Wind up the music box", House.ToggleMusic);
        if (House.Props.TryGetValue("piano", out var piano))
        {
            int note = 0;
            int[] tune = { 0, 4, 7, 5, 4, 2, 4, 0, -3, 0, 2, 7, 5, 2, 0 };
            Usable.Box(piano, new Vector3(0, .8f, .2f), new Vector3(1.5f, .4f, .4f), () => "Play a note", () => Sfx.Once(House, "bell_small", piano.GlobalPosition + Vector3.Up, -8, .5f * Mathf.Pow(2, tune[note++ % tune.Length] / 12f)));
        }
        var plate = House.FindChildren("Cookie?", "", true, false).OfType<Node3D>().ToList();
        if (plate.Count > 0)
        {
            Cookies = plate.Count;
            Usable.Box(House, plate[0].GlobalPosition + new Vector3(.05f, .06f, 0), new Vector3(.34f, .16f, .34f), () => Cookies > 0 ? "Take a cookie" : "Only crumbs left", () =>
            {
                if (Cookies == 0) return;
                plate[--Cookies].Visible = false;
                Sfx.Once(House, "step_snow_2", plate[0].GlobalPosition, -14, 1.6f);
                Hud.Say(Cookies == 0 ? "That was the last one. Somebody will be cross." : "Ginger, and still warm.");
            });
        }
        Usable.Box(House, House.Hatch.GlobalPosition + new Vector3(0, -.21f, .06f), new Vector3(.42f, .46f, .16f), () => "Slide down the laundry chute", () => _ = SlideDown());
        Usable.Box(House, House.Lever.GlobalPosition, new Vector3(.22f, .28f, .12f), () => House.LightsOn ? "Turn the Christmas lights off" : "Turn the Christmas lights on", House.SwitchLights);
        var sill = (House.SashL.GlobalPosition + House.SashR.GlobalPosition) / 2;
        Usable.Box(House, sill + new Vector3(0, .75f, .12f), new Vector3(1.1f, 1.7f, .2f), () => "Ride the zip line to the tree house", () => _ = RideZip());
        Vector3 top = House.Places["Mark_LadderTop"], foot = House.Places["Mark_LadderFoot"];
        Usable.Box(House, new Vector3(top.X, top.Y + .55f, top.Z + .55f), new Vector3(.7f, 1.1f, .3f), () => "Climb down the rope ladder", () => _ = Climb(false));
        Usable.Box(House, new Vector3(foot.X, foot.Y + 1.2f, foot.Z - .65f), new Vector3(.8f, 2.2f, .25f), () => "Climb up to the tree house", () => _ = Climb(true));
    }

    /// <summary>Out of the attic window on a bicycle handlebar, over the back yard, onto the platform in the big tree.</summary>
    async Task RideZip()
    {
        if (Busy) return;
        Chuting = true;
        Player.Frozen = true;
        var path = House.ZipPath;
        var c = new Curve3D();
        foreach (var p in path) c.AddPoint(p);
        float len = c.GetBakedLength();
        var w = CreateTween().SetParallel().SetTrans(Ease);
        w.TweenProperty(House.SashL, "rotation:y", Mathf.DegToRad(105), .9f);
        w.TweenProperty(House.SashR, "rotation:y", Mathf.Pi - Mathf.DegToRad(105), .9f);
        Sfx.Once(House, "door_open", path[0], -10, 1.3f);
        var hang = new Vector3(0, -.42f, .16f);
        await Fly(new Transform3D(Basis.LookingAt(path[^1] - path[0] - Vector3.Up * 2), path[1] + hang), 1.1f);
        var wind = Sfx.Flat(this, "wind_loop", true, -30, true);
        var rope = Sfx.Flat(this, "chute_slide", false, -9, true);
        rope.PitchScale = 1.6f;
        var bar = House.Handlebar.Position;
        float d = path[0].DistanceTo(path[1]), v = 1.2f, t = 0, end = len - 1.3f;
        while (d < end)
        {
            float dt = (float)GetProcessDeltaTime();
            t += dt;
            float left = end - d;
            v = Mathf.Min(Mathf.Min(v + 4.2f * dt, 11), Mathf.Max(.9f, Mathf.Sqrt(2 * 7.5f * left)));      // gathers speed, brakes softly before the tree
            d = Mathf.Min(end, d + v * dt);
            var p = c.SampleBaked(d);
            var dir = (c.SampleBaked(Mathf.Min(d + .6f, len)) - p).Normalized();
            float sway = Mathf.Sin(t * 1.9f) * .055f * Mathf.Min(1, t);
            House.Handlebar.Position = p;
            House.Handlebar.Rotation = new Vector3(0, Mathf.Atan2(-dir.X, -dir.Z), sway);
            var look = Basis.LookingAt((dir - Vector3.Up * Mathf.Lerp(.22f, .04f, d / len)).Normalized()) * new Basis(Vector3.Back, sway);
            Player.Cam.GlobalTransform = new Transform3D(Player.Cam.GlobalBasis.GetRotationQuaternion().Slerp(look.GetRotationQuaternion(), Mathf.Min(1, dt * 5)) is var q ? new Basis(q) : look, p + hang + House.Handlebar.Basis.X * sway * 2);
            wind.VolumeDb = Mathf.LinearToDb(Mathf.Clamp(v / 11, .02f, 1)) - 1;
            wind.PitchScale = .9f + v / 22;
            await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);
        }
        wind.QueueFree();
        rope.QueueFree();
        Sfx.Once(House, "step_wood_1", House.Places["Mark_ZipEnd"], -4, .8f);
        var to = House.Places["Mark_ZipEnd"];
        float yaw = Player.Cam.GlobalRotation.Y;
        Player.Teleport(to + Vector3.Up * .03f, yaw);
        to = Player.GlobalPosition;
        await Fly(new Transform3D(Basis.FromEuler(new Vector3(0, yaw, 0)), to + Vector3.Up * (Player.Eye - .22f)), .35f);
        await Fly(new Transform3D(Basis.FromEuler(new Vector3(0, yaw, 0)), to + Vector3.Up * Player.Eye), .35f);
        House.Handlebar.Position = bar;
        House.Handlebar.Rotation = House.SashL.Rotation = Vector3.Zero;
        House.SashR.Rotation = new Vector3(0, Mathf.Pi, 0);
        Player.Frozen = false;
        Chuting = false;
    }

    async Task Climb(bool up)
    {
        if (Busy) return;
        Chuting = true;
        Player.Frozen = true;
        Vector3 top = House.Places["Mark_LadderTop"], foot = House.Places["Mark_LadderFoot"], eye = Vector3.Up * Player.Eye;
        var face = Basis.LookingAt(new Vector3(0, -.12f, -1));
        var low = new Transform3D(face, new Vector3(top.X, foot.Y + Player.Eye, foot.Z - .30f));
        var high = new Transform3D(face, new Vector3(top.X, top.Y + 1.25f, foot.Z - .30f));
        await Fly(up ? low : high, .7f);
        for (int i = 0; i < 6; i++)
        {
            await Fly(low.InterpolateWith(high, up ? (i + 1) / 6f : 1 - (i + 1) / 6f), .38f);
            Sfx.Once(House, "step_wood_2", Player.Cam.GlobalPosition, -14, .8f + .05f * i);
        }
        var to = up ? top : foot;
        float yaw = up ? 0 : Mathf.Pi;
        Player.Teleport(to + Vector3.Up * .08f, yaw);
        to = Player.GlobalPosition;
        await Fly(new Transform3D(Basis.FromEuler(new Vector3(0, yaw, 0)), to + eye), .7f);
        Player.Frozen = false;
        Chuting = false;
    }

    void UsePhone()
    {
        if (Uneasy)
        {
            Hud.Say("Nobody is on the line. It is warm, as if somebody had just been holding it.", 5);
            Sfx.Once(House, "switch", _handset.GlobalPosition, -10);
            _handset.Position = _hook;
            _handset.Rotation = Vector3.Zero;
            Uneasy = false;
            return;
        }
        Sfx.Once(House, "switch", _handset.GlobalPosition, -10);
        Hud.Say("A dial tone. No messages.", 3);
    }

    Vector3 _hook;

    /// <summary>After the computer game: upstairs in the hall, somebody has taken the receiver off the hook.</summary>
    void MakeUneasy()
    {
        if (Uneasy || _handset == null) return;
        Uneasy = true;
        _hook = _handset.Position;
        _handset.Position = new Vector3(.02f, .032f, .19f);
        _handset.Rotation = new Vector3(0, .5f, 0);
        _handset.ResetPhysicsInterpolation();
    }

    public void GameFinished(GameScreen s)
    {
        if (s == Pc) MakeUneasy();
    }

    static Tween.TransitionType Ease => Tween.TransitionType.Sine;

    async Task Fly(Transform3D to, float time)
    {
        var from = Player.Cam.GlobalTransform;
        var tw = CreateTween().SetTrans(Ease).SetEase(Tween.EaseType.InOut);
        tw.TweenMethod(Callable.From<float>(t => Player.Cam.GlobalTransform = from.InterpolateWith(to, t)), 0f, 1f, time);
        await ToSignal(tw, Tween.SignalName.Finished);
    }

    Transform3D SeatView(GameScreen s) => new Transform3D(Basis.Identity, s.Seat).LookingAt(s.Centre);

    public async void EnterScreen(GameScreen s)
    {
        if (Current != null || Moving) return;
        Moving = true;
        Seated = false;
        Player.Frozen = true;
        await Fly(SeatView(s), Player.Cam.GlobalPosition.DistanceTo(s.Seat) < .1f ? .05f : .8f);
        Sfx.Once(House, s.OnSound, s.Centre, -8);
        await Fly(s.Close(Player.Cam.Fov), 1.1f);
        Hud.Hush();
        Current = s;
        Moving = false;
        s.Start();
        FadeHouse(true);
    }

    public async void LeaveScreen()
    {
        if (Current == null || Moving) return;
        Moving = true;
        var s = Current;
        s.Stop();
        FadeHouse(false);
        Input.MouseMode = Testing ? Input.MouseModeEnum.Visible : Input.MouseModeEnum.Captured;
        Sfx.Once(House, s.OffSound, s.Centre, -10);
        await Fly(SeatView(s), 1f);
        Current = null;
        Moving = false;
        _seat = s;
        Seated = true;
        Hud.Say(s == Tv ? "WASD to get up, E to play on" : "WASD to stand up, E to go back in", 3);
    }

    GameScreen _seat;

    /// <summary>While a game fills the view the house is only a murmur.</summary>
    void FadeHouse(bool quiet)
    {
        _hushed = quiet;
        if (House.Music != null) House.Music.StreamPaused = quiet || !House.MusicOn;
    }

    bool _hushed;

    async Task SlideDown()
    {
        if (Busy) return;
        Chuting = true;
        Player.Frozen = true;
        var path = House.ChutePath;
        var h = CreateTween();
        h.TweenProperty(House.Hatch, "rotation:x", -1.35f, .35f);
        Sfx.Once(House, "door_open", path[0], -10, 1.4f);
        await Fly(new Transform3D(Basis.Identity, path[0] + new Vector3(0, 0, .45f)), .5f);
        var slide = Sfx.Flat(this, "chute_slide", false, -5, true);
        slide.Finished += slide.QueueFree;
        var c = new Curve3D();
        foreach (var p in path) c.AddPoint(p);
        float len = c.GetBakedLength();
        var tw = CreateTween().SetTrans(Tween.TransitionType.Quad).SetEase(Tween.EaseType.In);
        var from = Player.Cam.GlobalTransform;
        tw.TweenMethod(Callable.From<float>(d =>
        {
            var p = c.SampleBaked(d);
            var q = c.SampleBaked(Mathf.Min(d + .5f, len));
            var dir = (q - p).LengthSquared() > .001f ? (q - p).Normalized() : Vector3.Back;
            var look = Basis.LookingAt(dir, Mathf.Abs(dir.Y) > .95f ? Vector3.Right : Vector3.Up);
            Player.Cam.GlobalTransform = new Transform3D(new Basis(from.Basis.GetRotationQuaternion().Slerp(look.GetRotationQuaternion(), Mathf.Min(1, d * 1.4f))), p + Vector3.Down * .1f);
        }), 0f, len, 2.2f);
        await ToSignal(tw, Tween.SignalName.Finished);
        var to = House.Places["Mark_ChuteOut"];
        Player.Teleport(to + Vector3.Up * .05f, Mathf.Pi);
        to = Player.GlobalPosition;
        await Fly(new Transform3D(Basis.FromEuler(new Vector3(0, Mathf.Pi, 0)), to + Vector3.Up * Player.Eye), .7f);
        House.Hatch.Rotation = Vector3.Zero;
        Player.Frozen = false;
        Chuting = false;
    }

    public override void _Input(InputEvent e)
    {
        if (e is InputEventKey { Pressed: true, Echo: false, PhysicalKeycode: Key.F11 }) ToggleFullscreen();
        if (e is InputEventMouseButton { Pressed: true } && !Hud.MenuOpen && !Testing && Current == null) Input.MouseMode = Input.MouseModeEnum.Captured;
    }

    public override void _UnhandledInput(InputEvent e)
    {
        if (Current != null || Moving || Chuting) return;
        if (e.IsActionPressed("house_pause") || GetTree().Paused && e.IsActionPressed("ui_cancel")) { TogglePause(); return; }
        if (Seated && !GetTree().Paused)
        {
            if (e.IsActionPressed("house_use")) { EnterScreen(_seat); return; }
            foreach (var a in new[] { "house_forward", "house_back", "house_left", "house_right" })
                if (e.IsActionPressed(a)) { StandUp(); return; }
        }
    }

    async void StandUp()
    {
        Hud.Hush();
        Seated = false;
        Moving = true;
        var at = _seat.StandAt + Vector3.Up * .03f;
        var v = _seat.Centre - (at + Vector3.Up * Player.Eye);
        Player.Teleport(at, Mathf.Atan2(-v.X, -v.Z));
        at = Player.GlobalPosition;
        await Fly(new Transform3D(Basis.FromEuler(new Vector3(0, Player.Yaw, 0)), at + Vector3.Up * Player.Eye), .5f);
        Player.Frozen = false;
        Moving = false;
    }

    public void TogglePause()
    {
        bool on = !GetTree().Paused;
        GetTree().Paused = on;
        Hud.ShowMenu(on);
        Input.MouseMode = on || Testing ? Input.MouseModeEnum.Visible : Input.MouseModeEnum.Captured;
        if (!on) SaveSettings();
    }

    public void ToFrontDoor()
    {
        Hud.Hush();
        if (GetTree().Paused) TogglePause();
        Seated = false;
        _before = null;
        Player.Frozen = false;
        Player.Teleport(House.Places["Mark_Door"] + Vector3.Up * .1f, 0);
    }

    /// <summary>For the menu: out of any corner, back to the last place with room around it; pressed again, further back.</summary>
    public void Stuck()
    {
        Hud.Hush();
        if (GetTree().Paused) TogglePause();
        if (Seated) { StandUp(); return; }
        if (Moving || Chuting || Current != null) return;
        if (!Player.Unstick()) { ToFrontDoor(); return; }
        Hud.Say("Back to where there was room. Still stuck? Do it again and you go further back.", 5);
    }

    (Vector3 at, float yaw)? _before;
    public bool Watching => _before != null;

    /// <summary>Over to the other side of the street for the whole front of the house, and back to where you were.</summary>
    public void SeeLights()
    {
        Hud.Hush();
        if (GetTree().Paused) TogglePause();
        if (_before is { } b)
        {
            _before = null;
            Player.Teleport(b.at + Vector3.Up * .05f, b.yaw);
            return;
        }
        if (Moving || Chuting || Current != null) return;
        _before = (Seated ? _seat.StandAt : Player.GlobalPosition, Player.Yaw);
        Seated = false;
        Player.Frozen = false;
        var at = House.Places["Mark_Street"] + Vector3.Up * .1f;
        var v = new Vector3(0, 0, 0) - at;
        Player.Teleport(at, Mathf.Atan2(-v.X, -v.Z));
        Player.Pitch = .07f;
        Hud.Say("Esc, then \"Back inside\", takes you back.", 4);
    }

    public void ToggleFullscreen()
    {
        if (Testing) return;
        var w = GetWindow();
        w.Mode = w.Mode == Window.ModeEnum.Fullscreen ? Window.ModeEnum.Maximized : Window.ModeEnum.Fullscreen;
    }

    public void Click(string name) { _ui.Stream = Sfx.Get(name); _ui.Play(); }

    public void Quit() { SaveSettings(); GetTree().Quit(); }

    public override void _Notification(int what)
    {
        if (what == NotificationWMCloseRequest) SaveSettings();
        if (what == NotificationWMWindowFocusOut && Hud != null && !Testing && !Busy && !GetTree().Paused) TogglePause();
    }

    void LoadSettings()
    {
        var c = new ConfigFile();
        bool ok = !Testing && c.Load(Settings) == Error.Ok;
        Volume = ok ? c.GetValue("sound", "volume", .8f).AsSingle() : .8f;
        Player.Sensitivity = ok ? c.GetValue("mouse", "sensitivity", 1f).AsSingle() : 1;
    }

    void SaveSettings()
    {
        if (Testing) return;
        var c = new ConfigFile();
        c.SetValue("sound", "volume", Volume);
        c.SetValue("mouse", "sensitivity", Player.Sensitivity);
        c.Save(Settings);
    }

    double _breath;

    public override void _Process(double delta)
    {
        float d = (float)delta;
        string room = House.RoomAt(Player.GlobalPosition);
        Player.Ground = room switch { "outside" => Player.GlobalPosition.Y > 1 ? "wood" : Player.GlobalPosition.Y > -.45f ? "stone" : "snow", "kitchen" or "kitchenback" or "breakfast" or "sunroom" or "bath" or "parentsbath" or "powder" or "garage" or "basement" or "basementback" => "stone", "parents" => "carpet", _ => "wood" };
        void Mix(AudioStreamPlayer p, float db) => p.VolumeDb = Mathf.MoveToward(p.VolumeDb, _hushed ? -60 : db, d * 50);
        Mix(_wind, room == "outside" ? -9 : room.StartsWith("basement") ? -40 : -30);
        Mix(_room, room is "outside" or "garage" or "basement" or "basementback" ? -60 : -18);
        Mix(_cellar, room.StartsWith("basement") ? -10 : -60);
        if (_before != null && room != "outside") _before = null;          // walked back in by himself
        Hud.Hint(Busy || GetTree().Paused ? null : Player.Seen?.Label());
        if (Uneasy && _line != null && !_hushed)
        {
            _breath -= delta;
            if (_breath <= 0 && Player.GlobalPosition.DistanceTo(_line.GlobalPosition) < 4) { _breath = 14; _line.Play(); }
        }
    }
}
