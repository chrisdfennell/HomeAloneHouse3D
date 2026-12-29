using System.Collections.Generic;
using Godot;

namespace TvPlatformer;

/// <summary>The village on its snowy hill: title, attract loop and ending.</summary>
public partial class Diorama : Node3D
{
    public Hero Bim; public Sfx Sound; public bool Ending; public float Share = 1;   // share of all candles found, for the ending
    readonly List<(Node3D dark, Node3D lit, float when)> houses = new();
    readonly List<(Node3D node, Vector3 at, float seed)> friends = new();
    readonly Camera3D cam = new() { Fov = 42, Far = 260 }; readonly Node3D bell = new(); Node3D letters; float t, ring = 2.5f;

    public override void _Ready()
    {
        Air.Make(this, new("0e1738"), new("2a3d7a"), new("8a9dcb"), 1, new("8ea4d8"), 0.6f, new("ffe0b4"), 1.2f, new(-38, 42, 0), new("6f84ba"), 34, 120, 0.9f);
        var g = new Geo();
        g.Lathe(Vector3.Zero, Pal.Snow, 48, 0, -14, 60, -13, 44, -7, 34, -2.6f, 26, -0.7f, 18, -0.1f, 0, 0);
        for (int i = 0; i < 26; i++) { float a = i * 2.4f, r = 23 + i % 5 * 3.4f; var p = new Vector3(Mathf.Cos(a) * r, -1 - (r - 23) * 0.26f, Mathf.Sin(a) * r - 6); if (p.Z < 3) g.Fir(p, 5 + i * 5 % 7, i); }
        g.Fir(new(15, 0, -3), 7, 1).Fir(new(-14.5f, 0, -5), 8, 2).Fir(new(1.2f, 0, -9), 9, 3).Fir(new(17, -0.3f, 3), 4.5f, 0);
        // the bell tower
        g.Box(new(10, 4, -7), new(4, 8, 4), Pal.Night, 0.2f).Box(new(10, 8.2f, -7), new(4.8f, 0.5f, 4.8f), Pal.Cream, 0.12f);
        foreach (int x in new[] { -1, 1 }) foreach (int z in new[] { -1, 1 }) g.Box(new(10 + x * 1.75f, 9.9f, -7 + z * 1.75f), new(0.45f, 3.2f, 0.45f), Pal.Berry, 0.08f);
        g.Box(new(10, 11.6f, -7), new(4.8f, 0.4f, 4.8f), Pal.Cream, 0.1f).Lathe(new(10, 11.8f, -7), Pal.Pine, 4, 3.5f, 0, 0, 4).Lathe(new(10, 12.0f, -7), Pal.Snow, 4, 2.6f, 1.05f, 0, 4.1f);
        g.Box(new(10, 1.1f, -4.98f), new(1.3f, 2.2f, 0.12f), Pal.Berry, 0.05f);
        g.At(new(new Basis(Vector3.Up, 0), new(10, 5.4f, -4.95f))); AddChild(g.Node());
        var dial = Level.Dial(1.45f).Node(); dial.Position = new(10, 5.4f, -4.75f); dial.Scale = new(1, 1, 0.4f); AddChild(dial);
        AddChild(new Geo().Box(new(10, 5.75f, -4.35f), new(0.14f, 0.9f, 0.05f), Pal.Ink, 0.02f).Box(new(9.93f, 5.9f, -4.3f), new(0.09f, 1.2f, 0.05f), Pal.Berry, 0.02f).Node());
        bell.Position = new(10, 11.3f, -7); bell.AddChild(Goal.Bell(new Geo(), Vector3.Zero, 1.1f).Node()); AddChild(bell);

        (float x, float z, float s, int c)[] h = { (4.6f, -5, 2.5f, 0), (-1.5f, -6.5f, 2.6f, 1), (-6, -5.5f, 2.8f, 2), (-10.5f, -4.5f, 2.5f, 0), (14, -7, 2.6f, 1), (6.6f, -10, 2.8f, 2), (-4, -11, 3, 0), (-9, -11, 3, 1), (13.5f, -1.2f, 2.2f, 2), (2, -13, 3, 1) };
        for (int i = 0; i < h.Length; i++)
        {
            var (x, z, s, c) = h[i]; var at = new Transform3D(new Basis(Vector3.Up, Mathf.Sin(i * 5f) * 0.35f), new(x, -0.05f, z));
            Color wall = c == 0 ? Pal.Cream : c == 1 ? Pal.Wood : Pal.Slate, roof = c == 0 ? Pal.Pine : c == 1 ? Pal.Night : Pal.Berry;
            Node3D dark = new Geo().House(at, Vector3.One * s, wall, roof, false).Node(), lit = new Geo().House(at, Vector3.One * s, wall, roof, true).Node();
            AddChild(dark); AddChild(lit); houses.Add((dark, lit, 1.5f + i * 0.9f));
            bool on = Ending ? false : i % 3 == 0; dark.Visible = !on; lit.Visible = on;
        }
        AddChild(letters = new Node3D { Position = new(-6.9f, 5.7f, 3.4f) }); if (!Ending) letters.AddChild(Name3D().Node()); else letters.Visible = false;

        int muffs = Ending ? 5 : 2;
        for (int i = 0; i < muffs; i++)
        {
            Node3D root = new(), felt = new(), ears = new(), open = new(), shut = new(); Muff.Model(felt, ears, open, shut); root.AddChild(felt); root.AddChild(ears); AddChild(root);
            open.Visible = Ending; shut.Visible = !Ending; ears.Visible = !Ending;
            var at = Ending ? new Vector3(0.6f + i * 2.1f + (i >= 2 ? 1.9f : 0), -0.02f, 2.6f - Mathf.Abs(i - 2) * 0.5f) : new Vector3(7.2f + i * 2.2f, -0.02f, 3.4f - i * 0.9f);
            friends.Add((root, at, i * 1.3f));
        }
        for (int i = 0; i < (Ending ? 14 : 5); i++) { var k = new Candle { Home = Ending ? new(-3.4f + i * 1.02f, 0.45f, 5.6f + Mathf.Sin(i * 1.4f) * 0.5f) : new(-10.6f + i * 4.9f, 0.45f, 5.2f + i % 2 * 0.7f), Seed = i }; AddChild(k); }
        AddChild(Air.Snow(300, new(22, 5, 16))); GetChild<Node3D>(GetChildCount() - 1).Position = new(0, 12, 2);
        AddChild(new OmniLight3D { Position = new(3, 3.4f, 7), LightColor = new("ffcf8a"), LightEnergy = 1.6f, OmniRange = 12 });
        AddChild(cam); cam.MakeCurrent();
        Bim = new Hero { Size = Ending ? 1.5f : 2.1f }; AddChild(Bim); Draw(0);
    }

    static Geo Name3D()
    {
        var g = new Geo(); const float w = 0.78f, d = 1.0f, up = 0;
        // painted wooden letters, hung up like baubles
        foreach (float x in new[] { -4.2f, -2.75f, -0.6f, 0.6f, 2.23f, 4.47f }) g.Rod(new(x, up + 3.7f, 0), new(x, up + 14, 0), 0.035f, Pal.Cream, 5);
        void Bar(float x, float y, float sx, float sy, Color c) { g.Box(new(x, up + y, 0), new(sx, sy, d), c, 0.12f); }
        void Cap(float x, float y, float sx) { g.At(new Vector3(x, up + y, 0)); g.SnowCap(Vector3.Zero, sx / 2, d / 2, (int)(x * 7)); g.At(Vector3.Zero); }
        var b = Pal.Brass; float L = -3.35f;
        Bar(L - 0.85f, 1.9f, w, 3.8f, b); foreach (float y in new[] { 0.36f, 1.98f, 3.44f }) Bar(L + 0.1f, y, 1.5f, 0.72f, b); Bar(L + 0.95f, 1.17f, w, 1.3f, b); Bar(L + 0.78f, 2.72f, w, 1.1f, b); Cap(L - 0.15f, 3.81f, 2.1f);
        var r = Pal.Berry; Bar(0, 1.9f, w * 1.1f, 2.6f, r); Bar(0, 0.36f, 2.1f, 0.72f, r); Bar(0, 3.44f, 2.1f, 0.72f, r); Cap(0, 3.81f, 2.0f);
        var c = Pal.Cream; float M = 3.35f; Bar(M - 1.12f, 1.9f, w * 0.9f, 3.8f, c); Bar(M + 1.12f, 1.9f, w * 0.9f, 3.8f, c);
        foreach (int s in new[] { -1, 1 }) { g.At(new(new Basis(Vector3.Back, s * 0.36f), new(M + s * 0.42f, up + 2.3f, 0))); g.Box(Vector3.Zero, new(w * 0.8f, 2.7f, d * 0.92f), c, 0.1f); g.At(Vector3.Zero); }
        Cap(M - 1.12f, 3.81f, 0.72f); Cap(M + 1.12f, 3.81f, 0.72f);
        return g;
    }

    public void Draw(float dt)
    {
        t += dt; ring -= dt; bool now = ring <= 0; if (now) ring = Ending ? 3.6f : 6.5f;
        if (now && Ending) Sound?.Play("special", 1, 0.5f);
        var at = Ending ? new Vector3(5.6f, 0, 5) : new Vector3(2.7f, 0, 6.4f);
        float hop = Ending ? Mathf.Abs(Mathf.Sin(t * 3.2f)) * 0.35f : 0;
        Bim.Pose(dt, at + Vector3.Up * hop, Mathf.Pi + (Ending ? Mathf.Sin(t * 1.6f) * 0.3f : -0.25f + Mathf.Sin(t * 0.5f) * 0.2f), now);
        bell.Rotation = new(0, 0, Ending ? Mathf.Sin(t * 2.6f) * 0.5f : Mathf.Sin(t * 0.8f) * 0.02f);
        foreach (var (n, p, s) in friends) { float w = Mathf.Sin(t * (Ending ? 6.4f : 1.5f) + s); n.Position = p + Vector3.Up * (Ending ? Mathf.Abs(w) * 0.3f : 0); n.Rotation = new(0, Mathf.Pi + Mathf.Sin(t * 0.8f + s) * 0.3f, 0); n.Scale = new Vector3(1 + w * 0.03f, 1 - w * 0.04f, 1 + w * 0.03f) * 1.35f; }
        if (Ending) { int most = Mathf.CeilToInt(houses.Count * Mathf.Max(0.3f, Share)); for (int i = 0; i < houses.Count; i++) if (i < most && t > houses[i].when && !houses[i].lit.Visible) { houses[i].lit.Visible = true; houses[i].dark.Visible = false; } }
        foreach (var k in GetChildren()) if (k is Candle c) c.Draw(dt, t);
        if (Ending) { float e = Mathf.SmoothStep(0, 9, t); cam.Position = new Vector3(Mathf.Lerp(6, 3.6f, e) + Mathf.Sin(t * 0.13f) * 0.8f, Mathf.Lerp(3, 5.4f, e), Mathf.Lerp(12, 22, e)); cam.LookAt(new(Mathf.Lerp(6, 3.4f, e), Mathf.Lerp(1.6f, 5.0f, e), 0)); }
        else { float a = Mathf.Sin(t * 0.16f) * 0.085f; cam.Position = new Vector3(Mathf.Sin(a) * 23, 5.6f + Mathf.Sin(t * 0.11f) * 0.3f, 1 + Mathf.Cos(a) * 22); cam.LookAt(new(0, 4.3f, 0)); letters.Rotation = new(Mathf.Sin(t * 0.7f) * 0.03f, 0, Mathf.Sin(t * 0.5f) * 0.012f); }
    }
}
