using Godot;
using System;

namespace ChristmasHouse;

/// <summary>Crosshair, the "E" hint, short lines of text, the pause menu and fades.</summary>
public partial class Hud : CanvasLayer
{
    static readonly Color Cream = new("f4e6c8"), Ink = new("14202e"), Gold = new("e0ab52");
    Control _dot, _hint, _menu;
    Label _hintText, _line;
    ColorRect _fade;
    Tween _lineTween;
    public Button Resume, Street, Stuck;
    public string HintShown => _hint.Visible ? _hintText.Text : "";
    public bool MenuOpen => _menu.Visible;

    static StyleBoxFlat Plate(Color c, int pad, int round = 6) => new() { BgColor = c, CornerRadiusTopLeft = round, CornerRadiusTopRight = round, CornerRadiusBottomLeft = round, CornerRadiusBottomRight = round, ContentMarginLeft = pad, ContentMarginRight = pad, ContentMarginTop = pad / 2f, ContentMarginBottom = pad / 2f };

    static Label Text(string s, int size, Color c, bool outline = true)
    {
        var l = new Label { Text = s, MouseFilter = Control.MouseFilterEnum.Ignore };
        l.AddThemeFontSizeOverride("font_size", size);
        l.AddThemeColorOverride("font_color", c);
        if (outline) { l.AddThemeColorOverride("font_outline_color", new Color(0, 0, 0, .65f)); l.AddThemeConstantOverride("outline_size", 6); }
        return l;
    }

    public override void _Ready()
    {
        Layer = 10;
        var film = new CanvasLayer { Layer = 1 };
        var grain = new ColorRect { Material = new ShaderMaterial { Shader = GD.Load<Shader>("res://shaders/film.gdshader") }, MouseFilter = Control.MouseFilterEnum.Ignore };
        grain.SetAnchorsPreset(Control.LayoutPreset.FullRect);
        film.AddChild(grain);
        AddChild(film);
        ProcessMode = ProcessModeEnum.Always;
        _dot = new Panel { CustomMinimumSize = new Vector2(6, 6), MouseFilter = Control.MouseFilterEnum.Ignore };
        ((Panel)_dot).AddThemeStyleboxOverride("panel", Plate(new Color(1, 1, 1, .55f), 0, 3));
        AddChild(_dot);
        _dot.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.Center, Control.LayoutPresetMode.KeepSize);

        var centre = new CenterContainer { MouseFilter = Control.MouseFilterEnum.Ignore };
        AddChild(centre);
        centre.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);
        centre.OffsetTop = 150;
        var plate = new PanelContainer { MouseFilter = Control.MouseFilterEnum.Ignore };
        plate.AddThemeStyleboxOverride("panel", Plate(new Color(Ink, .82f), 14, 8));
        var row = new HBoxContainer { MouseFilter = Control.MouseFilterEnum.Ignore };
        row.AddThemeConstantOverride("separation", 12);
        var key = Text(" E ", 24, Ink, false);
        key.AddThemeStyleboxOverride("normal", Plate(Gold, 6, 5));
        row.AddChild(key);
        row.AddChild(_hintText = Text("", 24, Cream, false));
        plate.AddChild(row);
        centre.AddChild(plate);
        _hint = centre;
        _hint.Visible = false;

        AddChild(_line = Text("", 26, Cream));
        _line.HorizontalAlignment = HorizontalAlignment.Center;
        _line.AutowrapMode = TextServer.AutowrapMode.WordSmart;
        _line.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.BottomWide);
        _line.OffsetTop = -170;
        _line.OffsetLeft = 200;
        _line.OffsetRight = -200;
        _line.Modulate = Colors.Transparent;

        AddChild(_fade = new ColorRect { Color = Colors.Black, MouseFilter = Control.MouseFilterEnum.Ignore });
        _fade.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);
        BuildMenu();
    }

    void BuildMenu()
    {
        var m = Main.I;
        _menu = new ColorRect { Color = new Color(.02f, .04f, .08f, .72f), Visible = false };
        AddChild(_menu);
        _menu.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);
        var c = new CenterContainer();
        _menu.AddChild(c);
        c.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);
        var p = new PanelContainer { CustomMinimumSize = new Vector2(520, 0) };
        var skin = Plate(Ink, 36, 4);
        skin.ContentMarginTop = skin.ContentMarginBottom = 30;
        skin.BorderColor = Gold;
        skin.BorderWidthTop = 5;
        p.AddThemeStyleboxOverride("panel", skin);
        c.AddChild(p);
        var v = new VBoxContainer();
        v.AddThemeConstantOverride("separation", 14);
        p.AddChild(v);
        v.AddChild(Text("Paused", 40, Cream, false));
        Resume = AddButton(v, "Back to the house", m.TogglePause);
        AddSlider(v, "Volume", 0, 1, m.Volume, x => m.Volume = x);
        AddSlider(v, "Mouse sensitivity", .2f, 3, m.Player.Sensitivity, x => m.Player.Sensitivity = x);
        AddButton(v, "Full screen on or off  (F11)", m.ToggleFullscreen);
        Street = AddButton(v, "See the lights", m.SeeLights);
        Stuck = AddButton(v, "I'm stuck", m.Stuck);
        AddButton(v, "Take me to the front door", m.ToFrontDoor);
        AddButton(v, "Quit", m.Quit);
        var keys = Text("WASD walk    Shift hurry    Space jump    Ctrl or C crouch    E use    Esc pause\nController: sticks walk and look    A jump    B crouch    X use    LB hurry    Start pause", 17, new Color(Cream, .75f), false);
        keys.HorizontalAlignment = HorizontalAlignment.Center;
        v.AddChild(keys);
    }

    Button AddButton(Container to, string text, Action act)
    {
        var b = new Button { Text = text, CustomMinimumSize = new Vector2(0, 50), Alignment = HorizontalAlignment.Left };
        b.AddThemeFontSizeOverride("font_size", 24);
        foreach (var (s, bg, fg) in new[] { ("normal", new Color("22364b"), Cream), ("hover", Gold, Ink), ("focus", Gold, Ink), ("pressed", Cream, Ink) })
        {
            b.AddThemeStyleboxOverride(s, Plate(bg, 16, 4));
            b.AddThemeColorOverride(s == "normal" ? "font_color" : $"font_{s}_color", fg);
        }
        b.MouseEntered += () => { b.GrabFocus(); };
        b.FocusEntered += () => Main.I.Click("menu_move");
        b.Pressed += () => { Main.I.Click("menu_ok"); act(); };
        to.AddChild(b);
        return b;
    }

    static void AddSlider(Container to, string text, float lo, float hi, float now, Action<float> set)
    {
        var row = new HBoxContainer();
        var l = Text(text, 22, Cream, false);
        l.CustomMinimumSize = new Vector2(210, 0);
        row.AddChild(l);
        var s = new HSlider { MinValue = lo, MaxValue = hi, Step = .02, Value = now, SizeFlagsHorizontal = Control.SizeFlags.ExpandFill, SizeFlagsVertical = Control.SizeFlags.ShrinkCenter, CustomMinimumSize = new Vector2(0, 30) };
        s.ValueChanged += x => set((float)x);
        row.AddChild(s);
        to.AddChild(row);
    }

    public void Hint(string text)
    {
        _hint.Visible = text != null;
        _dot.Visible = !Main.I.Busy;
        if (text != null && _hintText.Text != text) _hintText.Text = text;
    }

    public void Say(string text, float seconds = 4)
    {
        _line.Text = text;
        _lineTween?.Kill();
        _lineTween = CreateTween();
        _lineTween.TweenProperty(_line, "modulate", Colors.White, .4);
        _lineTween.TweenInterval(seconds);
        _lineTween.TweenProperty(_line, "modulate", Colors.Transparent, .8);
    }

    /// <summary>The keys, for the first seconds.</summary>
    public void Keys(float seconds)
    {
        var row = new HBoxContainer { MouseFilter = Control.MouseFilterEnum.Ignore, Alignment = BoxContainer.AlignmentMode.Center, Modulate = Colors.Transparent };
        row.AddThemeConstantOverride("separation", 10);
        foreach (var (key, what) in new[] { ("WASD", "walk"), ("Shift", "hurry"), ("Space", "jump"), ("Ctrl", "crouch"), ("E", "use"), ("Esc", "menu") })
        {
            var k = Text($" {key} ", 20, Ink, false);
            k.AddThemeStyleboxOverride("normal", Plate(Gold, 5, 5));
            row.AddChild(k);
            var t = Text(what, 20, Cream);
            t.CustomMinimumSize = new Vector2(84, 0);
            row.AddChild(t);
        }
        AddChild(row);
        MoveChild(row, 1);
        row.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.BottomWide);
        row.OffsetTop = -84;
        row.OffsetBottom = -40;
        var tw = CreateTween();
        tw.TweenInterval(1.5);
        tw.TweenProperty(row, "modulate", Colors.White, .6);
        tw.TweenInterval(seconds);
        tw.TweenProperty(row, "modulate", Colors.Transparent, 1);
        tw.TweenCallback(Callable.From(row.QueueFree));
    }

    public void Hush()
    {
        _lineTween?.Kill();
        _line.Modulate = Colors.Transparent;
    }

    public Tween Fade(bool toBlack, float time)
    {
        var t = CreateTween();
        t.TweenProperty(_fade, "color:a", toBlack ? 1f : 0f, time);
        return t;
    }

    public void ShowMenu(bool on)
    {
        _menu.Visible = on;
        Street.Text = Main.I.Watching ? "Back inside" : "See the lights";
        if (on) Resume.GrabFocus();
    }
}
