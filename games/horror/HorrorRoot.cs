using System;
using System.Collections.Generic;
using System.Linq;
using Godot;

namespace BasementHorror;

/// <summary>
/// LOW WATER, a short game played on somebody else's computer. The host puts Horror.tscn in a SubViewport (1280x720, own World3D) and calls
/// Begin() and Halt(). Exited: the player pressed Esc (the host then calls Halt; the next Begin offers to continue). Finished: the ending ran.
/// Keys, sticks and mouse are read from the engine and the main window, so the host has to forward nothing.
/// </summary>
public partial class HorrorRoot : Node3D
{
    [Signal] public delegate void ExitedEventHandler();
    [Signal] public delegate void FinishedEventHandler();

    public enum Mode { Attract, Boot, Title, Play, Page, Paused, Caught, Ending, Card }

    /// Off in tests, so they never take the mouse.
    public static bool CaptureMouse = true;

    public bool Active { get; private set; }
    public Mode Now { get; private set; } = Mode.Attract;
    public World Place { get; private set; }
    public Gaugeman Him { get; private set; }
    public Ui Glass { get; private set; }

    // ---- the run
    public Vector3 At; public float Yaw, Pitch;
    public bool Lamp, Key, Mains, Pumps, Awake; public readonly bool[] Shut = new bool[3];
    public int Sluices => Shut.Count(s => s);
    public int TimesCaught { get; private set; }
    public float Played { get; private set; }
    public bool InRun { get; private set; }
    Vector3 _backAt; float _backYaw;

    class Thing { public string Id; public Vector3 At; public Func<string> Label; public Func<bool> There = () => true; public float Hold; public Action Do; public Action<float> While; public float Done; }
    readonly List<Thing> _things = new();
    Thing _focus;

    // ---- settings, kept while the program runs
    static float _crt = .6f, _bright = 1.2f, _look = 1f; static bool _invert, _toggle;
    public static void DefaultSettings() { _crt = .6f; _bright = 1.2f; _look = 1; _invert = _toggle = false; }

    bool _compat;
    SubViewport _low; Camera3D _cam; Snd _snd; ShaderMaterial _glassMat; Node3D _torch, _lampOnDesk, _keyOnBoard;
    bool _pad, _guard, _creep, _torchOn = true, _toldSplash, _toldSoft, _toldFar, _screenSet; float _t, _mode, _eye = 1.6f, _bob, _stride, _awakeWait, _noise, _ringEvery, _lastSpeed, _drip = 4, _hint; int _boot, _ring;
    Vector2 _mouse; Input.MouseModeEnum _mouseBefore; Action _pageDone; float _pageHold, _pageHeld; Window _window; Vector3 _camFrom; Vector2 _lookFrom;
    readonly Vector4[] _rings = new Vector4[8]; string _consoleShown = "";
    readonly RandomNumberGenerator _rng = new() { Seed = 11 };

    static readonly string[] BootText = { "LOW WATER   1.2", "(C) 1994 WET CELLAR SOFTWARE", "", "UNREGISTERED COPY. PASS IT ON.", "", "32 COLORS ........ OK", "SOUND ............ LISTENING", "FLOOR ............ DRY" };

    public override void _Ready()
    {
        Actions(); _compat = RenderingServer.GetCurrentRenderingMethod() == "gl_compatibility";
        _low = new SubViewport { OwnWorld3D = true, Size = new Vector2I(Ui.Wide, Ui.High), RenderTargetUpdateMode = SubViewport.UpdateMode.Always, AudioListenerEnable3D = true, HandleInputLocally = false, GuiDisableInput = true, Name = "Low" };
        AddChild(_low);
        _low.AddChild(new WorldEnvironment { Environment = new Godot.Environment { BackgroundMode = Godot.Environment.BGMode.Color, BackgroundColor = new Color(.004f, .006f, .010f), AmbientLightSource = Godot.Environment.AmbientSource.Disabled } });
        Place = new World(); Place.Build(); _low.AddChild(Place.Root);
        Him = new Gaugeman(Place) { Said = HeSaid }; _low.AddChild(Him.Body(Place));
        _cam = new Camera3D { Fov = 68, Near = .04f, Far = 80 }; _low.AddChild(_cam); _cam.MakeCurrent();
        _low.AddChild(_snd = new Snd());
        BuildHandheld();
        var ui = new CanvasLayer { Layer = 1 }; _low.AddChild(ui); ui.AddChild(Glass = new Ui());

        var layer = new CanvasLayer { Layer = 1 }; AddChild(layer);
        _glassMat = new ShaderMaterial { Shader = GD.Load<Shader>("res://games/horror/crt.gdshader") }; _glassMat.SetShaderParameter("screen", _low.GetTexture());
        var glass = new ColorRect { Material = _glassMat, MouseFilter = Control.MouseFilterEnum.Ignore }; layer.AddChild(glass); glass.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);

        Things(); Reset(); Halt();
        _window = GetTree().Root; _window.WindowInput += OnWindowInput;
    }

    public override void _ExitTree()
    {
        if (_window != null) _window.WindowInput -= OnWindowInput;
        if (Active && CaptureMouse) Input.MouseMode = _mouseBefore;
        _window = null;
    }

    // ---- what the host calls

    public void Begin()
    {
        if (Active) return;
        Active = true; _guard = true; _mouse = Vector2.Zero; _mouseBefore = Input.MouseMode;
        if (CaptureMouse) Input.MouseMode = Input.MouseModeEnum.Captured;
        Glass.ClearCaptions(); To(Mode.Boot); _boot = 0; _snd.Play("boot", -4);
    }

    public void Halt()
    {
        if (Active && CaptureMouse) Input.MouseMode = _mouseBefore;
        Active = false; _snd?.Quiet(); To(Mode.Attract); Glass.ClearCaptions(); Glass.Page = null;
    }

    void Leave() => EmitSignal(SignalName.Exited);

    // ---- input

    static void Actions()
    {
        void Add(string name, Godot.Key[] keys, JoyButton[] pads = null, (JoyAxis, float)[] axes = null)
        {
            if (InputMap.HasAction(name)) return;
            InputMap.AddAction(name, .25f);
            foreach (var k in keys) InputMap.ActionAddEvent(name, new InputEventKey { PhysicalKeycode = k });
            foreach (var p in pads ?? Array.Empty<JoyButton>()) InputMap.ActionAddEvent(name, new InputEventJoypadButton { ButtonIndex = p, Device = -1 });
            foreach (var (a, v) in axes ?? Array.Empty<(JoyAxis, float)>()) InputMap.ActionAddEvent(name, new InputEventJoypadMotion { Axis = a, AxisValue = v, Device = -1 });
        }
        Add("pc_forward", new[] { Godot.Key.W, Godot.Key.Up }, new[] { JoyButton.DpadUp }, new[] { (JoyAxis.LeftY, -1f) });
        Add("pc_back", new[] { Godot.Key.S, Godot.Key.Down }, new[] { JoyButton.DpadDown }, new[] { (JoyAxis.LeftY, 1f) });
        Add("pc_left", new[] { Godot.Key.A }, new[] { JoyButton.DpadLeft }, new[] { (JoyAxis.LeftX, -1f) });
        Add("pc_right", new[] { Godot.Key.D }, new[] { JoyButton.DpadRight }, new[] { (JoyAxis.LeftX, 1f) });
        Add("pc_look_left", new[] { Godot.Key.Left }, null, new[] { (JoyAxis.RightX, -1f) });
        Add("pc_look_right", new[] { Godot.Key.Right }, null, new[] { (JoyAxis.RightX, 1f) });
        Add("pc_look_up", new[] { Godot.Key.Pageup }, null, new[] { (JoyAxis.RightY, -1f) });
        Add("pc_look_down", new[] { Godot.Key.Pagedown }, null, new[] { (JoyAxis.RightY, 1f) });
        Add("pc_creep", new[] { Godot.Key.Shift, Godot.Key.Ctrl, Godot.Key.C }, new[] { JoyButton.LeftShoulder, JoyButton.B }, new[] { (JoyAxis.TriggerLeft, 1f) });
        Add("pc_use", new[] { Godot.Key.E, Godot.Key.Space, Godot.Key.Enter }, new[] { JoyButton.A });
        Add("pc_lamp", new[] { Godot.Key.F }, new[] { JoyButton.Y });
        Add("pc_menu", new[] { Godot.Key.Tab, Godot.Key.P }, new[] { JoyButton.Start });
        Add("pc_exit", new[] { Godot.Key.Escape }, new[] { JoyButton.Back });
    }

    void OnWindowInput(InputEvent e)
    {
        if (!Active) return;
        if (e is InputEventMouseMotion m) { _mouse += m.Relative; if (m.Relative.LengthSquared() > 4) _pad = false; }
        else if (e is InputEventKey) _pad = false;
        else if (e is InputEventJoypadButton || e is InputEventJoypadMotion { AxisValue: > .4f or < -.4f }) _pad = true;
    }

    bool Hit(string a) => !_guard && Input.IsActionJustPressed("pc_" + a);
    bool Held(string a) => !_guard && Input.IsActionPressed("pc_" + a);
    string K(string a) => (a, _pad) switch { ("use", false) => "E", ("use", true) => "A", ("creep", false) => "SHIFT", ("creep", true) => "LT", ("lamp", false) => "F", ("lamp", true) => "Y", ("menu", false) => "TAB", ("menu", true) => "START", ("exit", false) => "ESC", _ => "BACK" };

    // ---- the run: start, checkpoints, objectives

    static readonly Vector3 Start = new(7.6f, 0, 46.6f);

    public void Reset()
    {
        Lamp = Key = Mains = Pumps = Awake = false; Array.Clear(Shut); TimesCaught = 0; Played = 0; InRun = false;
        _toldSplash = _toldSoft = _toldFar = false; _torchOn = true; _screenSet = false; _creep = false;
        At = Start; Yaw = .75f; Pitch = -.12f; Save(Start, .75f); Him.Vanish(); Him.Glow = 0;
        foreach (var d in Place.Doors.Values) { d.Open = false; d.Slide = 0; }
        foreach (char ch in "123c") Place.SetFlood(ch, false, true);
        foreach (var t in _things) t.Done = 0;
        foreach (var w in Place.Wheels) w.Basis = Basis.Identity;
        ScreenText("LOW WATER", "", "PRESS", "ANY KEY");
    }

    void Save(Vector3 at, float yaw) { _backAt = at; _backYaw = yaw; }

    static readonly string[] SluiceNames = { "SETTLING", "FILTERS", "CULVERT" };

    public string Objective() =>
        !Lamp ? "TAKE THE LAMP FROM THE DESK" : !Key ? "TAKE THE GALLERY KEY FROM THE BOARD" : !Mains ? "CROSS THE GALLERY. SWITCH ON THE MAINS"
        : Sluices < 3 ? $"SHUT THE SLUICES {Sluices}/3: {string.Join(", ", SluiceNames.Where((_, i) => !Shut[i]))}" : !Pumps ? "PUMP HALL: START THE PUMPS"
        : World.Cell(At).Y >= 20 && World.Cell(At).X >= 22 ? "SIT DOWN" : "LEAVE BY OUTLET 4";

    void Progress() { Glass.Objective = Objective(); Glass.ObjectiveNew = 6; _snd.Play("objective", -6); }

    void Things()
    {
        void Add(string id, Vector3 at, Func<string> label, Action act, Func<bool> there = null, float hold = 0, Action<float> doing = null) =>
            _things.Add(new Thing { Id = id, At = at, Label = label, Do = act, There = there ?? (() => true), Hold = hold, While = doing });

        Add("lamp", new(2.7f, 1.1f, 43.2f), () => "TAKE THE LAMP", () => { Lamp = true; _snd.Play("pickup"); Glass.Caption("[The lamp is warm. Someone has just put it down.]"); Progress(); }, () => !Lamp);
        Add("log", new(2.6f, 1f, 45), () => "READ THE KEEPER'S LOG", () => Read(new[] { "KEEPER'S LOG. O. VANE", "", "9TH. Level up two inches. No rain.", "11TH. Sent the gauge man down to read it, with his rod and his lamp. He has not come up. The level still gets read.", "14TH. The pumps will not start until three sluices are shut: Settling, Filters, Culvert.", "15TH. Outlets 1 to 3 are choked. Outlet 4 runs to a cellar. Somebody has left a machine on down there. Do not use 4." }));
        Add("key", new(11.05f, 1.35f, 40.1f), () => "TAKE THE GALLERY KEY", () => { Key = true; _snd.Play("key"); ReadRules(); Progress(); }, () => !Key);
        Add("rules", new(9.8f, 1.6f, 40.1f), () => "READ THE NOTICE", ReadRules);
        Add("doorA", new(7, 1.3f, 39), () => Key ? "UNLOCK THE GATE" : "GATE: LOCKED", () =>
        {
            if (!Key) { Locked("[Locked. The key hangs on the board.]"); return; }
            if (!Lamp) { Locked("[Not without the lamp.]"); return; }
            OpenDoor('A');
        }, () => !Place.Doors['A'].Open);
        Add("doorS", new(7, 1.3f, 23), () => "OPEN", () => OpenDoor('S'), () => !Place.Doors['S'].Open);
        Add("mains", new(7, 1.5f, 16.2f), () => "THROW THE MAINS", () =>
        {
            Mains = true; _snd.Play("switch"); Save(new Vector3(7, 0, 19), Mathf.Pi); Glass.Caption("[Far off, big lamps come on one by one.]", 4); Glass.Caption("[Under the floor, something stops walking to listen.]", 5); Progress();
        }, () => !Mains, 1);
        Add("noteS", new(11.1f, 1f, 16.6f), () => "READ", () => Read(new[] { "To whoever has the night:", "", "The mains wake him a little. The wheels wake him a lot. Turn them from the dry, then let him come, let him listen, and let him lose interest.", "", "O. V." }));
        Add("doorE", new(19, 1.3f, 27), () => Mains ? "OPEN" : "PUMP HALL: NO POWER", () => { if (Mains) OpenDoor('E'); else Locked("[Dead. It wants the mains.]"); }, () => !Place.Doors['E'].Open);
        foreach (var (c, at) in new[] { ('N', new Vector3(31, 1.3f, 17)), ('F', new Vector3(43, 1.3f, 27)), ('C', new Vector3(31, 1.3f, 35)) }) Add("door" + c, at, () => "OPEN", () => OpenDoor(c), () => !Place.Doors[c].Open);
        Add("doorX", new(39, 1.3f, 35), () => "OUTLET 4: SEALED", () => Locked("[Sealed until the pumps run.]"), () => !Place.Doors['X'].Open);

        var wheels = new[] { new Vector3(31, 1.35f, 2.4f), new Vector3(63, 1.35f, 2.4f), new Vector3(19.5f, 1.35f, 45) };
        var stand = new[] { new Vector3(31, 0, 3.1f), new Vector3(63, 0, 3.1f), new Vector3(18.4f, 0, 45) };
        var notes = new[]
        {
            (new Vector3(29.8f, 1.5f, 2.05f), new[] { "He only ever goes down. Give him somewhere lower and he will go.", "", "O. V." }),
            (new Vector3(61.8f, 1.5f, 2.05f), new[] { "Shut a sluice and the hall gets wetter. That is not a fault. The water is looking for a way out.", "", "O. V." }),
            (new Vector3(16.05f, 1.5f, 44.5f), new[] { "I followed Outlet 4 on the old plans. It comes up in a cellar, under a house, beside a desk.", "", "There is a chair. Every time I look at the plan, somebody is sitting in it.", "", "O. V." }),
        };
        for (int i = 0; i < 3; i++)
        {
            int n = i;
            Add("wheel" + n, wheels[n], () => "HOLD: SHUT SLUICE " + (n + 1), () => ShutSluice(n, stand[n]), () => !Shut[n], 5, p =>
            {
                var w = Place.Wheels[n]; w.Basis = new Basis(w.GetMeta("axis").AsVector3(), p * 9);
            });
            Add("note" + n, notes[n].Item1, () => "READ", () => Read(notes[n].Item2));
        }
        Add("console", new(31, 1.45f, 27), () => Sluices < 3 ? "READ THE TERMINAL" : "PUMP TERMINAL", Terminal, () => !Pumps);
        Add("sit", new(49.3f, 1.3f, 48.75f), () => "SIT DOWN", () => { Glass.ClearCaptions(); _camFrom = _cam.Position; _lookFrom = new(Yaw, Pitch); To(Mode.Ending); _snd.Loop("wind", 0); }, () => Pumps);
    }

    void OpenDoor(char c) { Place.Doors[c].Open = true; _snd.PlayAt("door", Place.Doors[c].Center + Vector3.Up); if (c == 'A') { Awake = true; _awakeWait = 1; Save(new Vector3(7, 0, 41.2f), 0); } }
    void Locked(string why) { _snd.Play("door_locked"); Glass.Caption(why); }

    void ReadRules() => Read(new[] { "ALL KEEPERS: THE GAUGEMAN", "", "He is in the water, not in the room. Look DOWN. You will see his lamp.", "He is blind. He comes to splashing. In water, go softly (hold " + K("creep") + ") and he hears nothing.", "He cannot climb a painted edge. On the dry you are safe.", "If he is beside you, STAND STILL until he goes.", "", "You cast no reflection here. Try not to mind. He did not either, at first." });

    void ShutSluice(int n, Vector3 stand)
    {
        Shut[n] = true; Save(stand, n == 2 ? Mathf.Pi / 2 : Mathf.Pi); _snd.Play("switch", 0, .8f);
        Place.SetFlood((char)('0' + Sluices), true);
        Glass.Caption("[A sluice drops. Through the wall, the pump hall begins to fill.]", 5); Progress();
    }

    void Terminal()
    {
        if (Sluices < 3) { Read(new[] { "TALLOW STREET. PUMPS IDLE.", "", $"SLUICES SHUT: {Sluices} OF 3", "STILL OPEN: " + string.Join(", ", SluiceNames.Where((_, i) => !Shut[i])), "", "READER IN WATER: 1", "READINGS TODAY: EVERY MINUTE" }, screen: true); return; }
        Read(new[] { "TALLOW STREET. ALL SLUICES SHUT.", "", "OUTLET 1 ........ CHOKED", "OUTLET 2 ........ CHOKED", "OUTLET 3 ........ CHOKED", "OUTLET 4 ........ OPEN", "", "LOWEST ROOM CONNECTED: A CELLAR.", "ONE MACHINE ON. ONE CHAIR TAKEN.", "", "PUMP EVERYTHING TO OUTLET 4?" }, StartPumps, 2.5f, true);
    }

    void StartPumps()
    {
        Pumps = true; Him.Vanish(); _snd.Play("switch"); foreach (char c in "123") Place.SetFlood(c, false);
        Place.Doors['X'].Open = true; _snd.PlayAt("door", Place.Doors['X'].Center); Save(new Vector3(31, 0, 28.6f), 0);
        Glass.Caption("[The pumps take hold. All the water in the building starts to leave.]", 5); Glass.Caption("[A lamp goes down the drain with it.]", 6); Progress();
    }

    void Read(string[] text, Action done = null, float hold = 0, bool screen = false)
    {
        Glass.Page = text; Glass.PageScreen = screen; _pageDone = done; _pageHold = hold; _pageHeld = 0; _snd.Play("key", -10); To(Mode.Page);
    }

    void HeSaid(string what)
    {
        var at = Him.At;
        switch (what)
        {
            case "hunt": _snd.PlayAt("threat_far", at, 2); Glass.Caption($"[Something wades toward the noise{Where(at)}.]", 3); break;
            case "wait": _snd.PlayAt("threat_near", at); if ((at - At).Length() < 6) Glass.Caption("[He has stopped to listen.]", 3); break;
            case "beside": _snd.PlayAt("threat_breath", at, 3); Glass.Caption("[Breathing, under the floor. STAND STILL.]", 3.5f); break;
            case "leave": if ((at - At).Length() < 7) Glass.Caption("[He wades away.]", 2.5f); break;
        }
    }

    string Where(Vector3 p)
    {
        float a = Mathf.Wrap(MathF.Atan2(-(p.X - At.X), -(p.Z - At.Z)) - Yaw, -Mathf.Pi, Mathf.Pi);
        return MathF.Abs(a) < .7f ? ", ahead" : MathF.Abs(a) > 2.4f ? ", behind you" : a > 0 ? ", to the left" : ", to the right";
    }

    // ---- every frame

    void To(Mode m)
    {
        Now = m; _mode = 0; if (Glass == null) return;
        Glass.Title = m is Mode.Attract or Mode.Title; Glass.Boot = m == Mode.Boot ? BootText : null; Glass.BootLines = 0; Glass.Card = null; Glass.Menu = null; Glass.Pick = 0; Glass.Fade = 0; Glass.Dot = m == Mode.Play; Glass.Hint = "";
        Glass.TitleFoot = "A GAME FOR ONE PERSON, SITTING DOWN"; if (m != Mode.Page) Glass.Page = null;
        if (m != Mode.Play) { Glass.Prompt = ""; Glass.Hold = -1; }
        if (m is Mode.Ending or Mode.Attract or Mode.Title or Mode.Caught) Glass.Objective = ""; else if (InRun) Glass.Objective = Objective();
    }

    public override void _Process(double delta)
    {
        float dt = MathF.Min((float)delta, .05f); _t += dt; _mode += dt;
        if (_guard && _mode > .25f && !new[] { "use", "menu", "exit", "lamp" }.Any(a => Input.IsActionPressed("pc_" + a))) _guard = false;
        if (Active && !(_guard && Now == Mode.Boot) && Input.IsActionJustPressed("pc_exit")) { Leave(); if (!Active) return; }
        switch (Now)
        {
            case Mode.Boot:
                if ((int)(_mode * 3.2f) > _boot) { _boot++; if (_boot <= BootText.Length && BootText[_boot - 1] != "") _snd.Play("key", -14, 1.2f); }
                Glass.BootLines = _boot;
                if (_mode > 4 || Hit("use")) To(Mode.Title);
                break;
            case Mode.Title: TitleMenu(); break;
            case Mode.Play: Play(dt); break;
            case Mode.Page: Page(dt); break;
            case Mode.Paused: PauseMenu(); break;
            case Mode.Caught: CaughtTick(dt); break;
            case Mode.Ending: EndingTick(dt); break;
            case Mode.Card:
                Glass.CardShow = _mode * .75f; Glass.Fade = 1;
                if (_mode > 13 || _mode > 9 && Hit("use")) { InRun = false; Reset(); To(Mode.Title); EmitSignal(SignalName.Finished); }
                break;
        }
        if (Now is Mode.Attract or Mode.Title or Mode.Boot) Attract(dt);
        bool still = Now is Mode.Page or Mode.Paused;
        if (Now is Mode.Play or Mode.Ending or Mode.Caught || Now == Mode.Page) Place.Tick(dt);
        Ambience(dt); Shaders(dt); Glass.Tick(dt, still); _mouse = Vector2.Zero;
    }

    void Attract(float dt)
    {
        // Looking along the settling room; his lamp goes to and fro under the pillars and nothing stands above it.
        _cam.Position = new Vector3(31 + MathF.Sin(_t * .11f) * .6f, 1.25f, 14.6f); _cam.Rotation = new Vector3(-.17f, MathF.Sin(_t * .07f) * .08f, 0);
        float x = 31 + 7.5f * MathF.Sin(_t * .16f), v = MathF.Cos(_t * .16f);
        Him.Pose(dt, new Vector3(x, 0, 8.6f + MathF.Sin(_t * .3f)), MathF.Atan2(v, .55f), Mathf.Clamp(MathF.Abs(v) * 5, .3f, 1), 1);
        _torch.Visible = false; _lampOnDesk.Visible = !Lamp; _keyOnBoard.Visible = !Key;
        Ring(new Vector3(x, 0, 8.6f + MathF.Sin(_t * .3f)), .35f, dt);
    }

    static string Bar(float v) => new string('|', Mathf.RoundToInt(v * 10)).PadRight(10, '.');

    string[] Options() => new[] { "SCREEN GLASS " + Bar(_crt), "BRIGHTNESS   " + Bar((_bright - .8f) / 1f), "LOOK SPEED   " + Bar(_look / 2), "INVERT LOOK  " + (_invert ? "ON" : "OFF"), "SOFT STEP    " + (_toggle ? "PRESS" : "HOLD") };
    bool _options;

    bool OptionPick(int i)
    {
        int d = Hit("right") || Hit("look_right") ? 1 : Hit("left") || Hit("look_left") ? -1 : 0; bool use = Hit("use"); if (d == 0 && !use) return false;
        float s = d == 0 ? .1f : d * .1f; float Turn(float v) => d == 0 && v + s > 1.001f ? 0 : Mathf.Clamp(v + s, 0, 1);
        if (i == 0) _crt = Turn(_crt); else if (i == 1) _bright = .8f + Turn(_bright - .8f); else if (i == 2) _look = MathF.Max(.2f, Turn(_look / 2) * 2); else if (i == 3) _invert = !_invert; else if (i == 4) { _toggle = !_toggle; _creep = false; } else return false;
        _snd.Play("key", -8); return true;
    }

    void Walk(int n) { int d = Hit("back") ? 1 : Hit("forward") ? -1 : 0; if (d != 0) { Glass.Pick = (Glass.Pick + d + n) % n; _snd.Play("key", -12); } }

    void TitleMenu()
    {
        Glass.MenuFoot = $"{K("exit")}: STAND UP     SOUND AND A DARK ROOM ARE KIND TO THIS GAME";
        if (_options)
        {
            var o = Options(); Glass.Menu = o.Append("DONE").ToArray(); Walk(o.Length + 1);
            if (Glass.Pick == o.Length) { if (Hit("use")) { _options = false; Glass.Pick = 0; } } else OptionPick(Glass.Pick);
            return;
        }
        Glass.Menu = InRun ? new[] { "GO ON", "START OVER", "OPTIONS" } : new[] { "START", "OPTIONS" }; Walk(Glass.Menu.Length);
        if (!Hit("use")) return;
        string pick = Glass.Menu[Glass.Pick]; _snd.Play("key", -6);
        if (pick == "OPTIONS") { _options = true; Glass.Pick = 0; return; }
        if (pick != "GO ON") Reset();
        bool fresh = !InRun; InRun = true; To(Mode.Play); _guard = true;
        if (fresh) { Glass.Caption("[Night relief, Tallow Street. The day keeper has already gone.]", 5); Progress(); _hint = 7; }
    }

    void PauseMenu()
    {
        var o = Options(); Glass.MenuTitle = "WAITING"; Glass.Menu = new[] { "GO ON" }.Concat(o).Append("BACK TO THE LAST SAFE PLACE").ToArray(); Glass.MenuFoot = K("exit") + ": STAND UP"; Walk(Glass.Menu.Length);
        if (Hit("menu") || Glass.Pick == 0 && Hit("use")) { To(Mode.Play); _guard = true; }
        else if (Glass.Pick == o.Length + 1 && Hit("use")) { Retry(); To(Mode.Play); _guard = true; }
        else if (Glass.Pick > 0) OptionPick(Glass.Pick - 1);
    }

    void Page(float dt)
    {
        Glass.PageFoot = _pageHold > 0 ? $"HOLD {K("use")}: YES   {K("creep")}: NO" : K("use") + ": DONE"; Glass.Hold = _pageHold > 0 ? _pageHeld / _pageHold : -1;
        if (_mode < .3f) return;
        if (_pageHold <= 0) { if (Hit("use") || Hit("menu")) { To(Mode.Play); _guard = true; } return; }
        if (Hit("creep") || Hit("menu")) { To(Mode.Play); _guard = true; return; }
        _pageHeld = Held("use") ? _pageHeld + dt : 0;
        if (_pageHeld >= _pageHold) { To(Mode.Play); _guard = true; _pageDone?.Invoke(); }
    }

    void Play(float dt)
    {
        Played += dt;
        if (Hit("menu")) { To(Mode.Paused); return; }
        if (Hit("lamp") && Lamp) { _torchOn = !_torchOn; _snd.Play("switch", -10, 1.5f); }

        // looking
        float turn = Input.GetAxis("pc_look_right", "pc_look_left"), tilt = Input.GetAxis("pc_look_down", "pc_look_up"); if (_guard) turn = tilt = 0;
        Yaw += turn * MathF.Abs(turn) * 2.6f * _look * dt - _mouse.X * .0023f * _look;
        Pitch = Mathf.Clamp(Pitch + (tilt * MathF.Abs(tilt) * 1.9f * _look * dt - _mouse.Y * .0023f * _look) * (_invert ? -1 : 1), -1.45f, 1.3f);

        // walking
        if (_toggle) { if (Hit("creep")) _creep = !_creep; } else _creep = Held("creep");
        var push = _guard ? Vector2.Zero : Input.GetVector("pc_left", "pc_right", "pc_forward", "pc_back"); float pace = _creep ? 1.45f : 3.1f;
        var want = new Basis(Vector3.Up, Yaw) * new Vector3(push.X, 0, push.Y) * pace * dt; var was = At;
        At = Place.Move(At, want, .34f); float moved = (At - was).Length(); _lastSpeed = moved / MathF.Max(dt, .0001f);
        bool wet = Place.Wet(At); var cell = World.Cell(At);
        _stride += moved; if (moved > .0005f) _bob += moved * 3.4f;
        if (_stride > (_creep ? 1.1f : 1.55f))
        {
            _stride = 0; int foot = _rng.RandiRange(1, 3); _snd.Play("step_" + foot, _creep ? -22 : wet ? -5 : -11, wet ? .78f : 1.05f);
            if (wet) NewRing(At, _creep ? .25f : .8f);
            if (wet && !_creep)
            {
                Him.Hear(At, 15);
                if (!_toldSplash) { _toldSplash = true; Glass.Caption("[Your steps splash. It carries.]", 3); Glass.Hint = $"HOLD {K("creep")} TO GO SOFTLY"; _hint = 6; }
            }
        }
        _eye = Mathf.Lerp(_eye, (_creep ? 1.42f : 1.6f) + World.FloorY(At), 1 - MathF.Exp(-dt * 9));
        _cam.Position = new Vector3(At.X, _eye + MathF.Sin(_bob) * (_creep ? .012f : .03f), At.Z); _cam.Rotation = new Vector3(Pitch, Yaw, 0);
        if ((_hint -= dt) <= 0) Glass.Hint = ""; else if (Played < 7 && Glass.Hint == "") Glass.Hint = _pad ? "STICKS: WALK AND LOOK    A: USE" : "W A S D AND MOUSE    E: USE";

        // The dry middle of the pump hall is a safe place to come back to.
        if (Mains && !Pumps && cell.X >= 13 && cell.X <= 17 && cell.Y >= 12 && cell.Y <= 14) Save(new Vector3(31, 0, 28.6f), 0);
        if (Pumps && cell.Y >= 20 && cell.X >= 22 && !_screenSet) { _screenSet = true; Glass.Caption("[A small fan, running. Somebody left the machine on.]", 5); Progress(); }

        // things to use
        _focus = null; float best = .83f; var look = -_cam.Basis.Z;
        foreach (var t in _things)
        {
            if (!t.There()) continue; var d = t.At - _cam.Position; float len = d.Length(); if (len > 2.5f) continue;
            float dot = look.Dot(d / len) + (len < .9f ? .1f : 0); if (dot > best) { best = dot; _focus = t; }
        }
        Glass.Prompt = _focus == null ? "" : $"{K("use")}  {_focus.Label()}"; Glass.Hold = -1;
        if (_focus is { } f)
        {
            if (f.Hold <= 0) { if (Hit("use")) { f.Do(); if (Now != Mode.Play) return; } }
            else
            {
                Glass.Hold = f.Done / f.Hold;
                if (Held("use"))
                {
                    f.Done += dt; f.While?.Invoke(f.Done / f.Hold);
                    if (f.Id.StartsWith("wheel"))
                    {
                        if ((_noise -= dt) <= 0) { _noise = .9f; _snd.PlayAt("door_locked", f.At, 0, .55f); Him.Hear(At, 60); }
                        Glass.Caption("[The wheel shrieks.]", .6f);
                    }
                    if (f.Done >= f.Hold) { f.Done = f.Hold; f.Do(); }
                }
            }
        }

        // him
        if (Awake && !Pumps)
        {
            if (!Him.Here && (_awakeWait -= dt) <= 0) { _awakeWait = .7f; Him.Appear(At); }
            bool got = Him.Tick(dt, At, wet, _lastSpeed);
            float far = Him.Here ? new Vector2(Him.At.X - At.X, Him.At.Z - At.Z).Length() : 99;
            if (!_toldFar && far < 13 && Him.Glow > .8f && World.Cell(At).Y < 19) { _toldFar = true; Glass.Caption("[A lamp is burning in the water. There is no lamp in the room.]", 5); _snd.PlayAt("threat_far", Him.At); }
            if (got) { _camFrom = _cam.Position; _lookFrom = new(Yaw, Pitch); TimesCaught++; _snd.Quiet(); _snd.Play("caught", -5); Glass.ClearCaptions(); To(Mode.Caught); }
        }
        Him.Pose(dt, Him.At, Him.Facing, Him.Glow, Him.Is switch { Gaugeman.Mood.Hunt => 3, Gaugeman.Mood.Wait => 0, _ => 1 });
        if (Him.Here && Him.Is != Gaugeman.Mood.Wait) Ring(Him.At, .4f * Him.Glow, dt);
        Props();
    }

    void Props() { _torch.Visible = Lamp && _torchOn; _lampOnDesk.Visible = !Lamp; _keyOnBoard.Visible = !Key; }

    void Retry()
    {
        At = _backAt; Yaw = _backYaw; Pitch = -.15f; Him.Vanish(); Him.Glow = 0; _awakeWait = 1.5f; _creep = false; _lastSpeed = 0; _eye = 1.6f + World.FloorY(At);
    }

    void CaughtTick(float dt)
    {
        // The floor lets go: down through the water and over, until his side is the right way up.
        float k = Mathf.SmoothStep(0, 1, Mathf.Clamp((_mode - .25f) / 2.2f, 0, 1)); var to = Him.At - At; float yaw = to.LengthSquared() < .01f ? _lookFrom.X : MathF.Atan2(-to.X, -to.Z);
        var flat = to with { Y = 0 }; var back = flat.LengthSquared() < .01f ? Vector3.Zero : flat.Normalized() * MathF.Min(0, flat.Length() - 1.7f);
        _cam.Position = _camFrom.Lerp(Place.Move(At, back, .3f) + Vector3.Down * 1.55f, k); _cam.Rotation = new Vector3(Mathf.Lerp(_lookFrom.Y, 0, k), Mathf.LerpAngle(_lookFrom.X, yaw, Mathf.Min(1, k * 1.6f)), k * Mathf.Pi);
        Him.Pose(dt, Him.At, MathF.Atan2(At.X - Him.At.X, At.Z - Him.At.Z), 1, 0); _torch.Visible = false;
        Glass.Fade = Mathf.Clamp((_mode - 3.6f) / .7f, 0, 1);
        if (_mode > 2.4f && _mode - dt <= 2.4f) { Glass.Caption("[A whisper] \"One keeper. Five foot nine.\"", 2.4f); _snd.Play("whisper"); }
        if (_mode < 5.2f) return;
        Retry(); To(Mode.Play); Glass.ClearCaptions(); Glass.Caption("[You come up on the dry, coughing. Nothing you shut has opened.]", 4); Glass.ObjectiveNew = 4;
    }

    void ScreenText(params string[] l) => Place.Mats["screen"].SetShaderParameter("tex", Tex.Sign(l, 64, 50, new Color(.03f, .08f, .09f), new Color(.70f, .95f, .75f), 1, false));

    void EndingTick(float dt)
    {
        bool At_(float s) => _mode >= s && _mode - dt < s;
        var chair = new Vector3(49.3f, 1.32f, 48.0f); float k = Mathf.SmoothStep(0, 1, Mathf.Clamp(_mode / 2.5f, 0, 1));
        // 0-7 the screen, 7-10 around, 10-15.5 him, 15.5-18 back to the screen
        float round = Mathf.SmoothStep(0, 1, Mathf.Clamp((_mode - 8) / 3.2f, 0, 1)) - Mathf.SmoothStep(0, 1, Mathf.Clamp((_mode - 16) / 1.8f, 0, 1));
        _cam.Position = _camFrom.Lerp(chair, k);
        _cam.Rotation = new Vector3(Mathf.Lerp(Mathf.Lerp(_lookFrom.Y, .06f, k), -.62f, round), Mathf.LerpAngle(_lookFrom.X, Mathf.Pi, k) + round * 2.95f, 0);
        if (At_(2.8f)) ScreenText("LOW WATER", "", "OUTLET 4", "IN USE");
        if (At_(3.2f)) { Place.SetFlood('c', true); Glass.Caption("[Water, coming up through the floor. It is in no hurry.]", 4); _snd.Play("drip"); }
        if (At_(6.4f)) ScreenText("", "LOOK DOWN", "");
        if (At_(7.6f)) _snd.Play("threat_near", -4);
        Him.Pose(dt, new Vector3(48.7f, 0, 43.3f), .1f, Mathf.Clamp((_mode - 6.5f) / 2.5f, 0, 1), 0);
        if (At_(11.6f)) { _snd.Play("whisper"); Glass.Caption("[A whisper] \"Lower. Thank you.\"", 3.2f); }
        if (At_(16.2f)) ScreenText("HE HEARS", "THE KEYS");
        if (At_(17.8f)) _snd.Play("ending");
        Glass.Fade = Mathf.Clamp((_mode - 20) / 1.6f, 0, 1); _torch.Visible = false;
        if (_mode > 22) { To(Mode.Card); Glass.Card = new[] { "TALLOW STREET IS DRY.", "", "THE WATER HAD TO GO SOMEWHERE.", "IT GOES TO THE LOWEST ROOM WITH A LIGHT ON.", "", "IS YOUR FLOOR DRY?", "", "LOW WATER   (C) 1994 WET CELLAR SOFTWARE" }; }
    }

    // ---- sound, light, ripples

    void Ambience(float dt)
    {
        if (!Active) return;
        bool play = Now is Mode.Play or Mode.Page or Mode.Paused; float far = Him.Here ? new Vector2(Him.At.X - At.X, Him.At.Z - At.Z).Length() : 99;
        _snd.Loop("music_title", Now == Mode.Title ? .5f : 0); _snd.Loop("wind", play && !Pumps ? .28f : 0);
        _snd.Loop("hum", play && Mains ? Pumps ? .7f : .22f : Now == Mode.Ending ? .3f : 0);
        _snd.Loop("heartbeat", Now == Mode.Play && far < 7 ? Mathf.Clamp(1.1f - far / 7, 0, .9f) : 0);
        if (play && (_drip -= dt) <= 0) { _drip = _rng.RandfRange(3, 10); _snd.PlayAt("drip", At + new Vector3(_rng.RandfRange(-6, 6), 1, _rng.RandfRange(-6, 6)), -6, _rng.RandfRange(.85f, 1.15f)); }
    }

    void NewRing(Vector3 p, float power) { _rings[_ring] = new Vector4(p.X, p.Z, 0, power); _ring = (_ring + 1) % 8; }
    void Ring(Vector3 p, float power, float dt) { if ((_ringEvery -= dt) <= 0) { _ringEvery = 1.1f; NewRing(p, power); } }

    void Shaders(float dt)
    {
        for (int i = 0; i < 8; i++) { _rings[i].Z += dt; _rings[i].W = MathF.Max(0, _rings[i].W - dt * .4f); }
        bool attract = Now is Mode.Attract or Mode.Title or Mode.Boot; float power = attract ? .5f : Pumps ? .55f + .05f * MathF.Sin(_t * 1.7f) : Mains ? 1 : 0;
        var p = _cam.Position; p.Y = MathF.Abs(p.Y); var dir = -_cam.Basis.Z; float on = Lamp && _torchOn && !attract && Now != Mode.Ending ? 1 : 0;
        if (Now == Mode.Caught) on *= Mathf.Clamp(1 - _mode, 0, 1);
        p += _cam.Basis.X * .22f - _cam.Basis.Y * .15f;
        var him = HimLamp(); float glow = HimGlow();
        foreach (var m in Place.Mats.Values)
        {
            m.SetShaderParameter("t", _t); m.SetShaderParameter("power", power); m.SetShaderParameter("lamp_pos", p); m.SetShaderParameter("lamp_dir", dir); m.SetShaderParameter("lamp_on", on);
            m.SetShaderParameter("him_pos", him); m.SetShaderParameter("him_glow", glow);
        }
        Place.LeverArm.Rotation = new Vector3(0, 0, Mathf.LerpAngle(Place.LeverArm.Rotation.Z, Mains ? 3.05f : 0, 1 - MathF.Exp(-dt * 7)));
        Place.Mats["bulb"].SetShaderParameter("emit", .12f + power * 1.1f);
        var w = Place.Water; w.SetShaderParameter("t", _t); w.SetShaderParameter("power", power); w.SetShaderParameter("lamp_pos", p); w.SetShaderParameter("lamp_dir", dir); w.SetShaderParameter("lamp_on", on); w.SetShaderParameter("rings", _rings);
        _glassMat.SetShaderParameter("crt", _crt); _glassMat.SetShaderParameter("bright", _bright * (_compat ? 1.4f : 1)); // the Compatibility renderer comes out darker
        string line = Pumps ? "PUMPING" : $"SHUT {Sluices}/3"; if (line != _consoleShown) { _consoleShown = line; Place.ConsoleText("TALLOW ST", "", "SLUICES", line, Pumps ? "TO: 4" : "_"); }
    }

    Vector3 HimLamp() { var b = _himBody.Position; return new Vector3(b.X, 0, b.Z) + (_himBody.Basis * new Vector3(.52f, 0, .75f)) with { Y = 0 } + Vector3.Up * .7f; }
    float HimGlow() => _himBody.Visible ? 1 : 0;
    Node3D _himBody;

    void BuildHandheld()
    {
        _himBody = Him.BodyNode; var lit = new Color(.55f, 0, 1);
        var t = new Builder((_, _) => lit);
        t.Tube("dark", new(.24f, -.21f, -.62f), new(.26f, -.27f, -.22f), .034f, .034f, 7); t.Tube("red", new(.232f, -.195f, -.74f), new(.24f, -.21f, -.62f), .062f, .040f, 8); t.Tube("dark", new(.25f, -.30f, -.32f), new(.27f, -.42f, -.14f), .05f, .07f, 6);
        _torch = t.Build(Place.Mats, false); _cam.AddChild(_torch);
        var d = new Builder((_, _) => new Color(.8f, 0, 1));
        d.Tube("red", new(2.55f, 1.05f, 43.1f), new(2.68f, 1.05f, 43.2f), .065f, .045f, 8); d.Tube("beige", new(2.68f, 1.05f, 43.2f), new(2.92f, 1.03f, 43.38f), .036f, .036f, 7); _low.AddChild(_lampOnDesk = d.Build(Place.Mats, false));
        var k = new Builder((_, _) => new Color(.8f, 0, 1));
        k.Box("bulb", new(11.02f, 1.22f, 40.07f), new(11.06f, 1.42f, 40.09f)); k.Box("bulb", new(11.06f, 1.22f, 40.07f), new(11.12f, 1.29f, 40.09f)); k.Tube("bulb", new(11.04f, 1.47f, 40.07f), new(11.04f, 1.47f, 40.1f), .055f, .055f, 8); _low.AddChild(_keyOnBoard = k.Build(Place.Mats, false));
    }
}
