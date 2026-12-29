using System;
using System.Collections.Generic;
using System.Linq;
using Godot;

namespace BasementHorror;

/// <summary>Everything lettered on the glass, drawn at 427x240 with the pixel font. Holds no rules; HorrorRoot fills it in.</summary>
public partial class Ui : Control
{
    public const int Wide = 427, High = 240;
    public static readonly Color Bone = new(.949f, .98f, .906f), Dim = new(.569f, .725f, .639f), Amber = new(.925f, .824f, .608f), Rust = new(.878f, .6f, .2f), Black = new(.012f, .016f, .031f);

    public string Objective = "", Prompt = "", Hint = ""; public float ObjectiveNew, Hold = -1, Fade; public bool Dot;
    public string[] Page; public string PageFoot = ""; public bool PageScreen;
    public string[] Menu; public int Pick; public string MenuTitle = "", MenuFoot = "";
    public bool Title; public string TitleFoot = "";
    public string[] Boot; public int BootLines;
    public string[] Card; public float CardShow; // slow lines on black
    readonly List<(string text, float left)> _captions = new();
    Texture2D _font;

    public override void _Ready() { _font = Tex.Font(); TextureFilter = TextureFilterEnum.Nearest; Size = new Vector2(Wide, High); MouseFilter = MouseFilterEnum.Ignore; }

    public void Caption(string s, float seconds = 3.5f)
    {
        _captions.RemoveAll(c => c.text == s); _captions.Add((s, seconds + s.Length * .02f));
        while (_captions.Count > 3) _captions.RemoveAt(0);
    }
    public void ClearCaptions() => _captions.Clear();
    public IEnumerable<string> Captions => _captions.Select(c => c.text);

    public void Tick(float dt, bool frozen)
    {
        if (!frozen) for (int i = _captions.Count - 1; i >= 0; i--) { var (t, l) = _captions[i]; if (l - dt <= 0) _captions.RemoveAt(i); else _captions[i] = (t, l - dt); }
        ObjectiveNew = MathF.Max(0, ObjectiveNew - dt); QueueRedraw();
    }

    void Text(string s, float x, float y, Color c, int size = 1, bool shade = true)
    {
        x = MathF.Round(x); y = MathF.Round(y);
        foreach (char ch in s)
        {
            if (ch > ' ' && ch <= '~')
            {
                var src = new Rect2((ch - 32) * 6, 0, 5, 7);
                if (shade) DrawTextureRectRegion(_font, new Rect2(x + size, y + size, 5 * size, 7 * size), src, Black);
                DrawTextureRectRegion(_font, new Rect2(x, y, 5 * size, 7 * size), src, c);
            }
            x += 6 * size;
        }
    }
    void Mid(string s, float y, Color c, int size = 1) => Text(s, (Wide - s.Length * 6 * size + size) / 2f, y, c, size);

    public static List<string> Wrap(string s, int chars)
    {
        var o = new List<string>(); string line = "";
        foreach (var w in s.Split(' ')) { if (line.Length + w.Length + 1 > chars && line != "") { o.Add(line); line = ""; } line += (line == "" ? "" : " ") + w; }
        o.Add(line); return o;
    }

    public override void _Draw()
    {
        if (Fade > 0) DrawRect(new Rect2(0, 0, Wide, High), new Color(Black, Fade));
        if (Boot != null)
        {
            DrawRect(new Rect2(0, 0, Wide, High), Black);
            for (int i = 0; i < Math.Min(BootLines, Boot.Length); i++) Text(Boot[i], 34, 44 + i * 13, i == 0 ? Bone : Dim);
            return;
        }
        if (Title)
        {
            DrawRect(new Rect2(0, 0, Wide, High), new Color(Black, .30f));
            Mid("LOW WATER", 46, Black, 6); Mid("LOW WATER", 43, Bone, 6);
            // the same words, standing under themselves
            for (int i = 0; i < 9; i++)
                for (int row = 0; row < 7; row++)
                {
                    char ch = "LOW WATER"[i]; if (ch == ' ') continue;
                    float wob = MathF.Round(MathF.Sin(Time.GetTicksMsec() / 700f + row * .9f) * (1 + row * .35f));
                    DrawTextureRectRegion(_font, new Rect2((Wide - 318) / 2 + i * 36 + wob, 88 + (6 - row) * 4, 30, 4), new Rect2((ch - 32) * 6, row, 5, 1), new Color(.282f, .439f, .416f, .8f - .09f * (6 - row)));
                }
            Mid("TALLOW STREET PUMPING STATION", 124, Amber);
            if (Menu == null) Mid(TitleFoot, 206, Dim);
        }
        if (Card != null)
        {
            float t = CardShow; int y = 84 - Card.Length * 4;
            foreach (var l in Card) { if (t > 0) Mid(l, y, new Color(Bone, Mathf.Clamp(t, 0, 1))); if (l != "") t -= 1.7f; y += 17; }
            return;
        }
        if (Menu != null)
        {
            int y = Title ? 146 : 74;
            if (!Title) { DrawRect(new Rect2(0, 0, Wide, High), new Color(Black, .72f)); Mid(MenuTitle, 42, Bone, 2); }
            for (int i = 0; i < Menu.Length; i++) { bool on = i == Pick; Mid(on ? "> " + Menu[i] + " <" : Menu[i], y + i * 13, on ? Bone : Dim); }
            Mid(MenuFoot, 226, new Color(.404f, .573f, .522f));
            return;
        }
        if (Title) return;
        if (Page != null)
        {
            var lines = Page.SelectMany(p => Wrap(p, 50)).ToList(); int h = lines.Count * 11 + 34, w = 330, x = (Wide - w) / 2, y = Math.Max(6, (High - h) / 2 - 8);
            DrawRect(new Rect2(x - 2, y - 2, w + 4, h + 4), Black); DrawRect(new Rect2(x, y, w, h), PageScreen ? new Color(.031f, .051f, .075f) : new Color(.812f, .671f, .435f));
            var ink = PageScreen ? new Color(.62f, .76f, .32f) : new Color(.063f, .047f, .043f);
            for (int i = 0; i < lines.Count; i++) Text(lines[i], x + 14, y + 12 + i * 11, ink, 1, false);
            Text(PageFoot, x + w - 14 - PageFoot.Length * 6, y + h - 13, PageScreen ? Bone : new Color(.34f, .09f, .075f), 1, false);
            if (Hold > 0) DrawRect(new Rect2(x + 14, y + h - 11, 110 * Hold, 4), Bone);
        }
        else
        {
            if (Objective != "")
            {
                var c = ObjectiveNew > 0 ? Bone : Dim; float w = Objective.Length * 6 + 9;
                DrawRect(new Rect2(8, 8, w, 13), new Color(Black, .72f)); DrawRect(new Rect2(8, 8, 2, 13), ObjectiveNew > 0 ? Rust : Dim); Text(Objective, 14, 11, c, 1, false);
            }
            if (Dot) DrawRect(new Rect2(Wide / 2, High / 2, 2, 2), new Color(Prompt != "" ? Bone : Dim, .9f));
            if (Prompt != "")
            {
                float w = Prompt.Length * 6 + 10; DrawRect(new Rect2((Wide - w) / 2, 140, w, 13), new Color(Black, .75f)); Mid(Prompt, 143, Bone);
                if (Hold >= 0) { DrawRect(new Rect2(Wide / 2 - 41, 156, 82, 6), Black); DrawRect(new Rect2(Wide / 2 - 40, 157, 80 * Hold, 4), Rust); }
            }
            if (Hint != "") Mid(Hint, 34, Amber);
        }
        var cap = _captions.SelectMany(c => Wrap(c.text, 62)).ToList();
        for (int i = 0; i < cap.Count; i++)
        {
            float y = High - 14 - (cap.Count - i) * 12, w = cap[i].Length * 6 + 8;
            DrawRect(new Rect2((Wide - w) / 2, y - 2, w, 12), new Color(Black, .8f)); Mid(cap[i], y, Bone);
        }
    }
}
