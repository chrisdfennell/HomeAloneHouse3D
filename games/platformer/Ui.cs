using System.Collections.Generic;
using Godot;

namespace TvPlatformer;

/// <summary>Everything flat: paper gift tags, big type, the row of little bells. Drawn for 1280x720 and scaled to fit.</summary>
public partial class Ui : Control
{
    public PlatformerRoot Game; public float Fade; public float Clock;
    FontVariation bold, medium;
    static readonly Color Paper = Pal.Cream, Ink = Pal.Ink;

    public override void _Ready()
    {
        MouseFilter = MouseFilterEnum.Ignore;
        var f = GD.Load<Font>("res://games/platformer/fonts/Quicksand.ttf");
        FontVariation W(int w) => new() { BaseFont = f, VariationOpentype = new Godot.Collections.Dictionary { { TextServerManager.GetPrimaryInterface().NameToTag("wght"), w } } };
        bold = W(700); medium = W(600);
    }
    public override void _Process(double delta) { Clock += (float)delta; QueueRedraw(); }

    float Text(string s, float x, float y, int size, Color c, int align = -1, bool heavy = true)   // y is the baseline; align -1 left, 0 middle, 1 right
    {
        Font f = heavy ? bold : medium; float w = f.GetStringSize(s, HorizontalAlignment.Left, -1, size).X;
        DrawString(f, new(align < 0 ? x : align == 0 ? x - w / 2 : x - w, y), s, HorizontalAlignment.Left, -1, size, c); return w;
    }
    float Wide(string s, int size) => bold.GetStringSize(s, HorizontalAlignment.Left, -1, size).X;

    /// <summary>A gift tag: cut corners on the left, a hole with a string.</summary>
    void Tag(Rect2 r, bool hole = true, float a = 1)
    {
        float k = Mathf.Min(26, r.Size.Y * 0.36f); Vector2 p = r.Position, e = r.End;
        Vector2[] q = { new(p.X + k, p.Y), new(e.X, p.Y), new(e.X, e.Y), new(p.X + k, e.Y), new(p.X, e.Y - k), new(p.X, p.Y + k) };
        var sh = new Vector2[6]; for (int i = 0; i < 6; i++) sh[i] = q[i] + new Vector2(5, 7);
        DrawColoredPolygon(sh, new(Pal.Black, 0.45f * a)); DrawColoredPolygon(q, new(Paper, a));
        var o = new Vector2[7]; for (int i = 0; i < 7; i++) { var v = q[i % 6]; o[i] = v + (r.GetCenter() - v).Sign() * 7; }
        DrawPolyline(o, new(Pal.Berry, a), 2.5f, true);
        if (hole) { DrawCircle(new(p.X + 24, r.GetCenter().Y), 8, new(Ink, a)); DrawArc(new(p.X + 24, r.GetCenter().Y), 10, 0, Mathf.Tau, 24, new(Pal.Brass, a), 4, true); }
    }

    void Bell(Vector2 c, float s, Color col, Color line)
    {
        Vector2[] b = { new(-0.16f, -0.95f), new(0.16f, -0.95f), new(0.5f, -0.6f), new(0.58f, 0.2f), new(0.95f, 0.65f), new(-0.95f, 0.65f), new(-0.58f, 0.2f), new(-0.5f, -0.6f) };
        var o = new Vector2[8]; for (int i = 0; i < 8; i++) o[i] = c + b[i] * (s + 5); DrawCircle(c + new Vector2(0, s * 0.8f), s * 0.28f + 4, line); DrawColoredPolygon(o, line);
        for (int i = 0; i < 8; i++) o[i] = c + b[i] * s; DrawCircle(c + new Vector2(0, s * 0.8f), s * 0.28f, col); DrawColoredPolygon(o, col);
    }
    void Wax(Vector2 c, float s)
    {
        DrawRect(new(c.X - s * 0.4f - 4, c.Y - s * 0.3f - 4, s * 0.8f + 8, s * 1.3f + 8), Pal.Black); DrawCircle(c + new Vector2(0, -s * 0.62f), s * 0.36f + 4, Pal.Black);
        DrawRect(new(c.X - s * 0.4f, c.Y - s * 0.3f, s * 0.8f, s * 1.3f), Pal.Cream); DrawCircle(c + new Vector2(0, -s * 0.6f), s * 0.32f, Pal.Flame);
        DrawColoredPolygon(new[] { c + new Vector2(-s * 0.26f, -s * 0.78f), c + new Vector2(0, -s * 1.45f), c + new Vector2(s * 0.26f, -s * 0.78f) }, Pal.Flame);
    }

    /// <summary>Text with [keys] drawn as key caps, centred on x.</summary>
    void Keys(string s, float x, float y, int size, Color c)
    {
        var parts = new List<(string t, bool key)>(); foreach (var a in s.Split('[')) { int i = a.IndexOf(']'); if (i < 0) parts.Add((a, false)); else { parts.Add((a[..i], true)); parts.Add((a[(i + 1)..], false)); } }
        float w = 0; foreach (var (t, k) in parts) w += Wide(t, size) + (k ? 26 : 0); x -= w / 2;
        foreach (var (t, k) in parts)
        {
            float tw = Wide(t, size);
            if (k) { DrawStyleBox(Cap, new(x, y - size * 0.92f, tw + 26, size * 1.26f)); Text(t, x + 13, y, size, Paper); x += tw + 26; } else { Text(t, x, y, size, c); x += tw; }
        }
    }
    static StyleBoxFlat cap;
    static StyleBoxFlat Cap { get { if (cap == null) { cap = new StyleBoxFlat { BgColor = Pal.Ink, BorderColor = Pal.Black, BorderWidthBottom = 5 }; cap.SetCornerRadiusAll(9); } return cap; } }
    public static void Release() => cap = null;

    void Menu(string[] items, int at, float x, float y, float w)
    {
        for (int i = 0; i < items.Length; i++)
        {
            bool on = i == at; float yy = y + i * 68, push = on ? 16 : 0;
            if (on) { Tag(new(x + push, yy, w, 60)); Bell(new(x + push + 64, yy + 28), 15 + Mathf.Sin(Clock * 3) * 0.8f, Pal.Brass, Ink); Text(items[i], x + push + 98, yy + 42, 36, Ink); }
            else { DrawRect(new(x + 30, yy + 4, w - 30, 52), new(Pal.Black, 0.62f)); Text(items[i], x + 98, yy + 42, 34, Pal.Snow); }
        }
    }
    void Outlined(string s, float x, float y, int size, Color c, int align = 0)
    {
        float w = Wide(s, size); float px = align < 0 ? x : align == 0 ? x - w / 2 : x - w;
        DrawStringOutline(bold, new(px, y), s, HorizontalAlignment.Left, -1, size, 14, Pal.Black); DrawString(bold, new(px, y), s, HorizontalAlignment.Left, -1, size, c);
    }
    static string Clocked(float t) => $"{(int)t / 60}:{(int)t % 60:00}";

    string Hint(string key) => (key, Game.UsingPad) switch
    {
        ("move", false) => "[W A S D] to walk,  [MOUSE] to look around", ("move", true) => "[LEFT STICK] to walk,  [RIGHT STICK] to look",
        ("jump", false) => "[SPACE] to jump. Hold it to go higher", ("jump", true) => "[A] to jump. Hold it to go higher",
        ("double", false) => "Press [SPACE] again in the air", ("double", true) => "Press [A] again in the air",
        ("chime", false) => "[E] rings your chime: sleepy blocks wake up", ("chime", true) => "[X] rings your chime: sleepy blocks wake up",
        ("muff", _) => "A Muff! Chime close by and it wakes too",
        ("lamp", _) => "Lamp houses remember you",
        ("tray", _) => "Hop on when the tray comes near",
        ("biscuit", _) => "Biscuits crumble. Keep going!",
        ("sweep", _) => "Jump over the striped arm",
        ("cog", _) => "Cogs carry you round",
        ("pend", _) => "Let the weight swing by, then run",
        _ => ""
    };
    string shown = ""; float hintA;

    public override void _Draw()
    {
        var size = GetViewportRect().Size; float k = Mathf.Min(size.X / 1280, size.Y / 720);
        DrawSetTransform((size - new Vector2(1280, 720) * k) / 2, 0, Vector2.One * k);
        float dt = (float)GetProcessDeltaTime();
        switch (Game.State)
        {
            case Screen.Attract:
                Outlined("and the Big Hush", 96, 392, 56, Pal.Snow, -1); break;
            case Screen.Title:
                Outlined("and the Big Hush", 96, 392, 56, Pal.Snow, -1);
                Menu(Game.Items, Game.Pick, 64, 436, 430);
                Foot(Game.UsingPad ? "[A] choose    [BACK] leave the TV" : "[SPACE] choose    [ESC] leave the TV"); break;
            case Screen.Choose:
                Outlined("Choose a level", 96, 392, 56, Pal.Snow, -1); Menu(Game.Items, Game.Pick, 64, 436, 560); break;
            case Screen.Play: case Screen.Paused: Hud(dt); if (Game.State == Screen.Paused) Paused(); break;
            case Screen.Done: Done(); break;
            case Screen.Ending: Ending(); break;
        }
        if (Fade > 0.001f) DrawRect(new(-size.X, -size.Y, size.X * 4, size.Y * 4), new(Pal.Black, Fade));
        DrawSetTransform(Vector2.Zero);
    }
    void Foot(string s)
    {
        float w = Wide(s.Replace("[", "").Replace("]", ""), 28) + 26 * (s.Split('[').Length - 1) + 44;
        DrawRect(new(1256 - w, 652, w, 54), new(Pal.Black, 0.7f)); Keys(s, 1256 - w / 2, 689, 28, Pal.Snow);
    }

    void Hud(float dt)
    {
        var l = Game.Level; if (l == null) return;
        for (int i = 0; i < 3; i++) Bell(new(62 + i * 62, 58), 24, i < Game.Hero.Health ? Pal.Brass : Pal.Slate.Darkened(0.35f), Pal.Black);
        string n = $"{l.Taken}/{l.Candles.Count}"; Outlined(n, 1240, 76, 46, Pal.Snow, 1); Wax(new(1240 - Wide(n, 46) - 38, 60), 24);
        float since = Game.SinceStart;
        if (since < 3.6f && Game.State == Screen.Play)
        {
            float a = Mathf.Min(1, Mathf.Min(since * 3, (3.6f - since) * 2)); float x = 640 - (1 - a) * 60; float w = Wide(Levels.Names[l.Id - 1], 54) + 150;
            Tag(new(x - w / 2, 170, w, 118), true, a); Text($"Level {l.Id}", x + 14, 212, 28, new(Pal.Berry.Darkened(0.1f), a), 0); Text(Levels.Names[l.Id - 1], x + 14, 266, 54, new(Ink, a), 0);
        }
        bool want = l.Hint != "" && since > 3.2f && Game.State == Screen.Play;
        if (want && (shown == l.Hint || hintA <= 0)) { shown = l.Hint; hintA = Mathf.MoveToward(hintA, 1, dt * 5); } else hintA = Mathf.MoveToward(hintA, 0, dt * 5);
        if (hintA > 0)
        {
            string s = Hint(shown); float w = Wide(s.Replace("[", "").Replace("]", ""), 34) + 130 + (s.Split('[').Length - 1) * 26, y = 626 + (1 - hintA) * 110;
            Tag(new(640 - w / 2, y, w, 70)); Keys(s, 652, y + 47, 34, Ink);
        }
    }
    void Paused()
    {
        DrawRect(new(-400, -400, 2080, 1520), new(Pal.Black, 0.6f)); Outlined("Paused", 640, 210, 76, Pal.Snow); Menu(Game.Items, Game.Pick, 390, 264, 500);
        Keys(Game.UsingPad ? "[BACK] leave the TV" : "[ESC] leave the TV", 640, 640, 28, Pal.Snow);
    }
    void Done()
    {
        var l = Game.Level; float a = Mathf.SmoothStep(1.2f, 1.9f, Game.SinceStart); if (a <= 0) return;
        float y = 70 + (1 - a) * -420; Tag(new(48, y, 590, 330)); Text("The bell is awake!", 358, y + 78, 56, Ink, 0); Text(Levels.Names[l.Id - 1], 358, y + 122, 32, Pal.Berry.Darkened(0.1f), 0);
        Wax(new(176, y + 198), 28); Text($"{l.Taken} of {l.Candles.Count} candles", 222, y + 212, 42, Ink); Text($"Time  {Clocked(l.Time)}", 222, y + 270, 42, Ink);
        if (l.Taken == l.Candles.Count) Text("Every single one!", 358, y + 308, 28, Pal.Pine.Darkened(0.2f), 0);
        if (Game.SinceStart > 1.9f) Menu(Game.Items, Game.Pick, 48, 440, 480);
    }
    void Ending()
    {
        float t = Game.SinceStart; float a = Mathf.SmoothStep(3.5f, 4.6f, t); if (a <= 0) return;
        Tag(new(56, 60 - (1 - a) * 300, 560, 250), true, 1); float y = 60 - (1 - a) * 300;
        Text("The Hush has lifted.", 104, y + 76, 46, Ink); Text($"You lit {Game.AllTaken} of {Game.AllCandles} candles", 104, y + 128, 32, Pal.Berry.Darkened(0.1f)); Text("Merry Christmas", 104, y + 206, 54, Pal.Pine.Darkened(0.25f));
        if (t > 7) Foot(Game.UsingPad ? "[A] goodnight, Bim" : "[SPACE] goodnight, Bim");
    }
}
