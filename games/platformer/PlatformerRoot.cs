using System;
using System.Collections.Generic;
using Godot;

namespace TvPlatformer;

public enum Screen { Attract, Title, Choose, Play, Paused, Done, Ending }

/// <summary>
/// BIM and the Big Hush, a small platformer for the television in the Christmas house.
/// Put Platformer.tscn in a SubViewport with its own World3D (made for 1280x720). It starts in the attract loop.
///   Begin()  somebody sits down: input on, title screen (with "Go on" if a level was left half way).
///   Halt()   somebody gets up: the same as Active = false, back to the quiet attract loop.
///   Exited   Esc, the pad's Back button or "Leave the TV" (the game has already set Active = false).
///   Finished the ending was seen through; the game goes back to its title and stays Active.
/// The mouse is only captured while Active, and put back as it was afterwards.
/// </summary>
public partial class PlatformerRoot : Node3D
{
    [Signal] public delegate void ExitedEventHandler();
    [Signal] public delegate void FinishedEventHandler();

    /// <summary>Loudness of everything, 0 to 1 (for a host that wants the TV softer from across the room).</summary>
    [Export] public float Volume { get => volume; set { volume = value; if (sfx != null) sfx.Volume = value; } }
    [Export] public string Bus = "Master";
    [Export] public float MouseSpeed = 0.0032f;
    [Export] public bool GrabMouse = true;
    /// <summary>Remember opened levels and best candle counts in user://tv_platformer.cfg.</summary>
    [Export] public bool Remember = true;
    [Export] public bool Active { get => active; set => SetActive(value); }

    public bool UsingPad;
    public Screen State { get; private set; } = Screen.Attract;
    public string[] Items { get; private set; } = Array.Empty<string>();
    public int Pick { get; private set; }
    public float SinceStart { get; private set; }
    public Level Level { get; private set; }
    public Hero Hero { get; private set; }
    public FollowCam Cam { get; private set; }
    public Sfx Sfx => sfx;
    public int AllTaken { get { int n = 0; foreach (int b in best) n += b; return n; } }
    public int AllCandles { get { int n = 0; foreach (int b in total) n += b; return n; } }
    public int Falls, Hits;   // counted for the tests

    const string SaveFile = "user://tv_platformer.cfg";
    bool active, armed, busy; float volume = 1, fade = 1, fadeTo; Action afterFade; Vector2 mouse;
    int open = 1; readonly int[] best = new int[3], total = new int[3];
    (int level, int lamp, bool[] taken, float time)? left;
    Sfx sfx; Ui ui; Diorama dio; InputTap tap; Input.MouseModeEnum? mouseWas;

    public override void _Ready()
    {
        PhysicsInterpolationMode = PhysicsInterpolationModeEnum.Off;
        TvInput.Register();
        AddChild(sfx = new Sfx { Volume = volume, Bus = Bus });
        var layer = new CanvasLayer { Layer = 1 }; AddChild(layer);
        ui = new Ui { Game = this }; ui.SetAnchorsPreset(Control.LayoutPreset.FullRect); layer.AddChild(ui);
        tap = new InputTap { Game = this }; GetTree().Root.CallDeferred(Node.MethodName.AddChild, tap);
        if (Remember) Load();
        Attract();
        if (active) { active = false; SetActive(true); }
        else if (GetTree().CurrentScene == this) Begin();   // started on its own: play at once
    }

    public override void _ExitTree()
    {
        FreeMouse();
        if (IsInstanceValid(tap)) tap.QueueFree();
        Geo.Release(); Candle.Release(); Ui.Release();
    }

    public void Begin() => SetActive(true);
    public void Halt() => SetActive(false);
    /// <summary>Esc: hand the player back to the room.</summary>
    public void Leave() { if (!active) return; SetActive(false); EmitSignal(SignalName.Exited); }

    void SetActive(bool on)
    {
        if (on == active) return;
        active = on; if (sfx == null) return;   // set before the scene is ready: _Ready picks it up
        mouse = Vector2.Zero;
        if (on)
        {
            armed = false; if (GrabMouse) { mouseWas = Input.MouseMode; Input.MouseMode = Input.MouseModeEnum.Captured; }
            sfx.Quiet = false; Title();
        }
        else { FreeMouse(); if (State is Screen.Play or Screen.Paused) Keep(); afterFade = null; busy = false; fadeTo = 0; Attract(); }
    }
    void FreeMouse() { if (mouseWas is { } m) { Input.MouseMode = m; mouseWas = null; } }
    void Keep() { var t = new bool[Level.Candles.Count]; for (int i = 0; i < t.Length; i++) t[i] = Level.Candles[i].Taken; left = (Level.Id, Level.LampAt, t, Level.Time); }

    public void OnMouse(Vector2 by) { if (active && State == Screen.Play) mouse += by; }

    // ---- screens ----

    void Village(bool ending)
    {
        if (dio != null && dio.Ending == ending && !ending) return;
        Clear(); dio = new Diorama { Ending = ending, Sound = sfx, Share = AllCandles > 0 ? AllTaken / (float)AllCandles : 1 }; AddChild(dio);
    }
    void Clear()
    {
        if (dio != null) { RemoveChild(dio); dio.QueueFree(); dio = null; }
        if (Level != null) { foreach (Node n in new Node[] { Level, Hero, Cam }) { RemoveChild(n); n.QueueFree(); } Level = null; Hero = null; Cam = null; }
    }
    void Attract() { Village(false); State = Screen.Attract; Items = Array.Empty<string>(); fade = Mathf.Max(fade, 0.6f); fadeTo = 0; sfx.Quiet = true; sfx.Music("music_title", 0.16f); }
    void Title()
    {
        Village(false); State = Screen.Title; SinceStart = 0; Pick = 0; sfx.Music("music_title", 0.6f);
        var m = new List<string>(); if (left != null) m.Add("Go on"); m.Add(left == null ? "Play" : "Start over"); if (open > 1) m.Add("Choose a level"); m.Add("Leave the TV"); Items = m.ToArray();
    }
    public void StartLevel(int id, bool resume = false)
    {
        Clear(); SinceStart = 0;
        Level = new Level(id) { Sound = sfx }; Hero = new Hero { Sound = sfx, Level = Level }; Level.Hero = Hero; Cam = new FollowCam { Hero = Hero };
        AddChild(Level); AddChild(Hero); AddChild(Cam); Cam.MakeCurrent();
        if (resume && left is { } r) Level.Restore(r.lamp, r.taken, r.time); left = null;
        total[id - 1] = Level.Candles.Count;
        Level.Struck += h => { Hits++; sfx.Play("hurt"); if (h <= 0) Again(); };
        Level.Fell += () => { if (busy) return; Falls++; sfx.Play("fall"); Hero.Health--; Again(); };
        Level.Won += () =>
        {
            Hero.Frozen = true; State = Screen.Done; SinceStart = 0; Pick = 0; Items = new[] { id < 3 ? "Next level" : "Wake the village", "Play it again" };
            best[id - 1] = Mathf.Max(best[id - 1], Level.Taken); open = Mathf.Max(open, Mathf.Min(3, id + 1)); if (Remember) Save();
            sfx.Music("", 0); sfx.Play("level_done");
        };
        State = Screen.Play; Items = Array.Empty<string>(); sfx.Music("music_" + id, 0.5f); PutBack();
    }
    void Again() { if (busy) return; Hero.Hurt = 9; Fade(() => { if (Hero.Health <= 0) Hero.Health = 3; Level.Again(); PutBack(); Hero.Hurt = 0; }, 3.4f); }
    void PutBack() { var (at, yaw) = Level.Spawn; Hero.Place(at, yaw); Cam.Cut(yaw); }

    void Fade(Action then, float speed = 4) { if (busy) return; busy = true; fadeTo = 1; fadeSpeed = speed; afterFade = then; }
    float fadeSpeed = 4;

    void Choose()
    {
        string s = Items[Pick]; sfx.Play("menu_ok");
        switch (State)
        {
            case Screen.Title:
                if (s == "Play" || s == "Start over") Fade(() => StartLevel(1)); else if (s == "Go on") Fade(() => StartLevel(left?.level ?? 1, true)); else if (s == "Leave the TV") Leave();
                else { State = Screen.Choose; Pick = 0; var m = new List<string>(); for (int i = 0; i < open; i++) m.Add(Levels.Names[i]); m.Add("Back"); Items = m.ToArray(); }
                break;
            case Screen.Choose: if (s == "Back") Title(); else { int id = Pick + 1; Fade(() => StartLevel(id)); } break;
            case Screen.Paused:
                if (Pick == 0) { State = Screen.Play; sfx.Music("music_" + Level.Id, 0.5f); }
                else if (Pick == 1) { int id = Level.Id; Fade(() => StartLevel(id)); } else { Keep(); Fade(Title); }
                break;
            case Screen.Done:
                int now = Level.Id; if (Pick == 1) Fade(() => StartLevel(now)); else if (now < 3) Fade(() => StartLevel(now + 1));
                else Fade(() => { Village(true); State = Screen.Ending; SinceStart = 0; Items = Array.Empty<string>(); sfx.Music("music_title", 0.6f); }, 2);
                break;
        }
    }

    // ---- every step ----

    static bool Hit(string a) => Input.IsActionJustPressed(a);

    public override void _PhysicsProcess(double delta)
    {
        if (Level == null || Hero == null || State is not (Screen.Play or Screen.Done)) return;
        float dt = Mathf.Min((float)delta, 0.05f);
        if (State == Screen.Play && active && armed && !busy)
        {
            var v = Input.GetVector(TvInput.Left, TvInput.Right, TvInput.Forward, TvInput.Back, 0.2f);
            Hero.Wish = v.Rotated(-Cam.Yaw); Hero.JumpHeld = Input.IsActionPressed(TvInput.Jump);
            if (Hit(TvInput.Jump)) Hero.PressJump();
            if (Hit(TvInput.Chime)) Hero.Chime();
        }
        else { Hero.Wish = Vector2.Zero; Hero.JumpHeld = false; }
        Level.Step(dt); Hero.Step(dt); if (!busy) Level.Touch(dt);
    }

    public override void _Process(double delta)
    {
        float dt = Mathf.Min((float)delta, 0.1f); SinceStart += dt;
        fade = Mathf.MoveToward(fade, fadeTo, dt * (fadeTo > 0 ? fadeSpeed : 2.6f));
        if (fadeTo > 0 && fade >= 1) { var f = afterFade; afterFade = null; fadeTo = 0; busy = false; f?.Invoke(); }
        ui.Fade = fade;

        if (active && !armed) { armed = true; foreach (var a in TvInput.All) if (Input.IsActionPressed(a)) armed = false; }
        else if (active && !busy) Menus();

        if (Level != null)
        {
            float frac = State == Screen.Paused ? 1 : (float)Engine.GetPhysicsInterpolationFraction(), d = State == Screen.Paused ? 0 : dt;
            Hero.Draw(d, frac); Level.Draw(d, frac);
            if (State == Screen.Play)
            {
                var stick = active && armed ? Input.GetVector(TvInput.CamLeft, TvInput.CamRight, TvInput.CamUp, TvInput.CamDown, 0.15f) : Vector2.Zero;
                Cam.Turn(mouse * MouseSpeed + stick * new Vector2(2.9f, 1.8f) * dt);
            }
            else if (State == Screen.Done) 
            {
                // Bim and the ringing bell on the right, the tag on the left
                float k = 1 - Mathf.Exp(-2.2f * dt), yaw = Level.EndYaw + 0.32f + Mathf.Sin(SinceStart * 0.25f) * 0.08f;
                Cam.Yaw = Mathf.LerpAngle(Cam.Yaw, yaw, k); Cam.Pitch = Mathf.Lerp(Cam.Pitch, -0.16f, k); Cam.Wanted = Mathf.Lerp(Cam.Wanted, 8.4f, k); Cam.HOffset = Mathf.Lerp(Cam.HOffset, -2.5f, k); Cam.Idle = 0;
                Hero.Facing = Mathf.LerpAngle(Hero.Facing, Cam.Yaw + Mathf.Pi, k * 1.6f);
            }
            mouse = Vector2.Zero;
            if (State != Screen.Paused) Cam.Step(dt, Level.Ahead);
        }
        dio?.Draw(dt);
    }

    void Menus()
    {
        if (State == Screen.Play && Hit(TvInput.Pause)) { State = Screen.Paused; Pick = 0; Items = new[] { "Carry on", "Start this level again", "Back to the title" }; sfx.Play("menu_ok"); sfx.Music("music_" + Level.Id, 0.2f); return; }
        if (State == Screen.Paused && Hit(TvInput.Pause)) { Pick = 0; Choose(); return; }
        if (State == Screen.Ending && SinceStart > 7 && (Hit(TvInput.Ok) || SinceStart > 45)) { sfx.Play("menu_ok"); Fade(() => { Title(); EmitSignal(SignalName.Finished); }, 2); return; }
        if (Items.Length == 0 || (State == Screen.Done && SinceStart < 1.9f)) return;
        int was = Pick; if (Hit(TvInput.Down)) Pick++; if (Hit(TvInput.Up)) Pick--; Pick = Mathf.PosMod(Pick, Items.Length); if (Pick != was) sfx.Play("menu_move");
        if (Hit(TvInput.Ok)) Choose();
    }

    void Load()
    {
        var c = new ConfigFile(); if (c.Load(SaveFile) != Error.Ok) return;
        open = Mathf.Clamp(c.GetValue("bim", "open", 1).AsInt32(), 1, 3); for (int i = 0; i < 3; i++) { best[i] = c.GetValue("bim", $"best{i}", 0).AsInt32(); total[i] = c.GetValue("bim", $"total{i}", 0).AsInt32(); }
    }
    void Save()
    {
        var c = new ConfigFile(); c.SetValue("bim", "open", open); for (int i = 0; i < 3; i++) { c.SetValue("bim", $"best{i}", best[i]); c.SetValue("bim", $"total{i}", total[i]); } c.Save(SaveFile);
    }
}
