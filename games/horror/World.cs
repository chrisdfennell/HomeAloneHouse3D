using System;
using System.Collections.Generic;
using System.Linq;
using Godot;

namespace BasementHorror;

public class Door
{
    public Vector2I Cell; public bool Open, AlongX; public float Slide; public Node3D Real, Mirror;
    public Vector3 Center => World.Center(Cell);
}

/// <summary>
/// Tallow Street pumping station, on a grid of two-meter cells. All floors are level with the water (y = 0) or one curb above it.
/// Everything is built twice, the second time upside down under the water: that is the reflection he walks in.
/// </summary>
public class World
{
    public const float Curb = .2f;

    // # wall  P pillar  T filter tank  . dry (curb)  ~ water  1 2 3 low floor that floods when that many sluices are shut  c cellar floor  letters: doors
    public static readonly string[] Map =
    {
        "##################################",
        "##########~~~~...~~~~#~~~~~~~~...#",
        "##########~~~~~~~~~~~#~TT~~TT~~~.#",
        "##########~~P~~~~~P~~#~TT~~TT~~~~#",
        "##########..~~...~~..#~~~~..~~~~~#",
        "##########~~P~~~~~P~~#~TT~~TT~TT~#",
        "##########~~~~~~~~~~~#~TT~~TT~TT~#",
        "##########~~~~...~~~~#.~~~~~~~~..#",
        "#.....#########N#######~##########",
        "#.....#########.#######~##########",
        "#.....####22113.31122#.~##########",
        "###S######2P1133311P2##~##########",
        "##~~~~~~~#311.....113##~##########",
        "##~~~~~~~E311.....113F.~##########",
        "##~~~~~~~#311.....113#############",
        "##~~~#####2P1133311P2#############",
        "##.~~#####22113.31122#############",
        "##~~~##########C###X##############",
        "##~~.##########~###.......########",
        "###A####~~~.~~~~~~######.#########",
        "#.....##~TT~TT~TT~####cccccc######",
        "#.....##~TT~~~~TT~####cccccc######",
        "#.....##~.#~TT~~~.####cccccc######",
        "#.....##~TT~TT~TT~####cccccc######",
        "#.....##~~~~~.~~~~####cccccc######",
        "##################################",
    };
    public static int W => Map[0].Length;
    public static int H => Map.Length;

    struct Room { public int C0, R0, C1, R1; public float Ceil; public string Wall, Floor; }
    static readonly Room[] Rooms =
    {
        new() { C0 = 1, R0 = 20, C1 = 5, R1 = 24, Ceil = 2.8f, Wall = "plaster", Floor = "wood" },
        new() { C0 = 1, R0 = 8, C1 = 5, R1 = 10, Ceil = 2.8f, Wall = "tile", Floor = "conc" },
        new() { C0 = 2, R0 = 12, C1 = 8, R1 = 18, Ceil = 3f, Wall = "brick", Floor = "conc" },
        new() { C0 = 10, R0 = 10, C1 = 20, R1 = 16, Ceil = 5.6f, Wall = "tile", Floor = "conc" },
        new() { C0 = 10, R0 = 1, C1 = 20, R1 = 7, Ceil = 4.4f, Wall = "brick", Floor = "conc" },
        new() { C0 = 22, R0 = 1, C1 = 32, R1 = 7, Ceil = 4f, Wall = "tile", Floor = "conc" },
        new() { C0 = 22, R0 = 8, C1 = 23, R1 = 13, Ceil = 2.6f, Wall = "brick", Floor = "conc" },
        new() { C0 = 8, R0 = 18, C1 = 17, R1 = 24, Ceil = 2.35f, Wall = "brick", Floor = "conc" },
        new() { C0 = 19, R0 = 18, C1 = 25, R1 = 19, Ceil = 2.4f, Wall = "plaster", Floor = "conc" },
        new() { C0 = 22, R0 = 20, C1 = 27, R1 = 24, Ceil = 2.5f, Wall = "plaster", Floor = "conc" },
    };
    static readonly Room Elsewhere = new() { Ceil = 2.4f, Wall = "metal", Floor = "metal" };

    static Room RoomAt(int c, int r)
    {
        if (char.IsLetter(At(c, r)) && At(c, r) is not ('c' or 'P' or 'T')) return Elsewhere;
        foreach (var m in Rooms) if (c >= m.C0 && c <= m.C1 && r >= m.R0 && r <= m.R1) return m;
        return Elsewhere;
    }

    public static char At(int c, int r) => c < 0 || r < 0 || c >= W || r >= H ? '#' : Map[r][c];
    public static bool Wall(int c, int r) => At(c, r) is '#' or 'P' or 'T';
    public static Vector2I Cell(Vector3 p) => new(Mathf.FloorToInt(p.X / 2), Mathf.FloorToInt(p.Z / 2));
    public static Vector3 Center(Vector2I c) => new(c.X * 2 + 1, 0, c.Y * 2 + 1);
    static bool IsDoor(char ch) => ch is 'A' or 'S' or 'E' or 'N' or 'F' or 'C' or 'X';
    static bool Raised(char ch) => ch == '.' || IsDoor(ch);

    public readonly Dictionary<char, Door> Doors = new();
    public readonly List<Rect2> Solids = new();
    public readonly Dictionary<string, ShaderMaterial> Mats = new();
    public readonly Node3D Root = new() { Name = "World" };
    public readonly List<Node3D> Wheels = new();
    public ShaderMaterial Water;
    readonly List<Lamp> _lamps = new();
    readonly Dictionary<char, float> _flood = new() { ['1'] = 0, ['2'] = 0, ['3'] = 0, ['c'] = 0 };
    readonly Dictionary<char, float> _floodGoal = new() { ['1'] = 0, ['2'] = 0, ['3'] = 0, ['c'] = 0 };
    readonly Dictionary<char, List<Node3D>> _floodNodes = new();
    public int FloodVersion { get; private set; }

    // ---- questions the game asks

    public bool Wet(Vector2I c)
    {
        char ch = At(c.X, c.Y);
        return ch == '~' || _flood.TryGetValue(ch, out float f) && f > .5f;
    }
    public bool Wet(Vector3 p) => Wet(Cell(p));
    public static float FloorY(Vector3 p) { var c = Cell(p); return Raised(At(c.X, c.Y)) ? Curb : 0; }
    public bool Blocked(int c, int r) => Wall(c, r) || Doors.TryGetValue(At(c, r), out var d) && d.Slide < .8f;

    /// Moves a round body of the given radius and slides it along walls, doors and machines.
    public Vector3 Move(Vector3 p, Vector3 by, float radius)
    {
        int n = Math.Max(1, Mathf.CeilToInt(by.Length() / .1f));
        for (int s = 0; s < n; s++)
        {
            p += by / n;
            for (int pass = 0; pass < 3; pass++)
            {
                var c = Cell(p);
                for (int r = c.Y - 1; r <= c.Y + 1; r++) for (int q = c.X - 1; q <= c.X + 1; q++) if (Blocked(q, r)) Push(ref p, new Rect2(q * 2, r * 2, 2, 2), radius);
                foreach (var b in Solids) Push(ref p, b, radius);
            }
        }
        return p;
    }

    static void Push(ref Vector3 p, Rect2 b, float radius)
    {
        float x = Mathf.Clamp(p.X, b.Position.X, b.End.X), z = Mathf.Clamp(p.Z, b.Position.Y, b.End.Y);
        float dx = p.X - x, dz = p.Z - z, d = MathF.Sqrt(dx * dx + dz * dz);
        if (d >= radius) return;
        if (d > .0001f) { p.X = x + dx / d * radius; p.Z = z + dz / d * radius; return; }
        float l = p.X - b.Position.X, rr = b.End.X - p.X, u = p.Z - b.Position.Y, v = b.End.Y - p.Z, m = MathF.Min(MathF.Min(l, rr), MathF.Min(u, v));
        if (m == l) p.X = b.Position.X - radius; else if (m == rr) p.X = b.End.X + radius; else if (m == u) p.Z = b.Position.Y - radius; else p.Z = b.End.Y + radius;
    }

    public bool Free(Vector3 p, float radius)
    {
        var q = Move(p, Vector3.Zero, radius);
        return q.DistanceTo(p) < .01f;
    }

    static readonly Vector2I[] Four = { new(1, 0), new(-1, 0), new(0, 1), new(0, -1) };

    /// Steps from a cell to every wet cell connected with it (-1: not connected). His whole map of the world.
    public int[] WetSteps(Vector2I from)
    {
        var d = new int[W * H]; Array.Fill(d, -1);
        if (!Wet(from)) return d;
        var q = new Queue<Vector2I>(); q.Enqueue(from); d[from.Y * W + from.X] = 0;
        while (q.Count > 0)
        {
            var c = q.Dequeue();
            foreach (var f in Four) { var n = c + f; if (Wet(n) && d[n.Y * W + n.X] < 0) { d[n.Y * W + n.X] = d[c.Y * W + c.X] + 1; q.Enqueue(n); } }
        }
        return d;
    }

    /// The wet cell nearest to a place, walking through open floor but never through a wall or a shut door.
    public Vector2I? NearestWet(Vector3 p, int within = 6)
    {
        var start = Cell(p); if (Wet(start)) return start;
        var seen = new HashSet<Vector2I> { start }; var q = new Queue<(Vector2I, int)>(); q.Enqueue((start, 0));
        while (q.Count > 0)
        {
            var (c, n) = q.Dequeue(); if (n >= within) continue;
            foreach (var f in Four.OrderBy(f => (Center(c + f) - p).LengthSquared()))
            {
                var m = c + f; if (Blocked(m.X, m.Y) || !seen.Add(m)) continue;
                if (Wet(m)) return m;
                q.Enqueue((m, n + 1));
            }
        }
        return null;
    }

    public void SetFlood(char ch, bool on, bool now = false)
    {
        _floodGoal[ch] = on ? 1 : 0;
        if (now) { _flood[ch] = _floodGoal[ch]; FloodVersion++; }
    }

    public bool Busy => _flood.Any(f => f.Value != _floodGoal[f.Key]);

    public void Tick(float dt)
    {
        foreach (char ch in new[] { '1', '2', '3', 'c' })
        {
            float was = _flood[ch]; if (was != _floodGoal[ch]) _flood[ch] = Mathf.MoveToward(was, _floodGoal[ch], dt / 7);
            if (was > .5f != _flood[ch] > .5f) FloodVersion++;
            Mats["low" + ch].SetShaderParameter("flood", _flood[ch] * .92f);
            foreach (var n in _floodNodes[ch]) n.Visible = _flood[ch] < 1;
        }
        foreach (var d in Doors.Values)
        {
            d.Slide = Mathf.MoveToward(d.Slide, d.Open ? 1 : 0, dt / 1.1f);
            var off = (d.AlongX ? Vector3.Right : Vector3.Back) * d.Slide * 1.86f;
            d.Real.Position = d.Center + off; d.Mirror.Position = d.Center + off;
        }
    }

    // ---- building

    Color Light(Vector3 v, Vector3 n)
    {
        float r = 0, g = 0;
        foreach (var l in _lamps)
        {
            var d = l.At - v; float len = d.Length(); if (len > l.Reach) continue;
            float k = l.Power * (.3f + .7f * MathF.Max(0, n.Dot(d / MathF.Max(len, .01f)))) * MathF.Pow(1 - len / l.Reach, 1.4f);
            if (n.Dot(d) < -.05f) k *= .25f;
            if (k < .01f || !Sees(v + n * .12f, l.At)) continue;
            if (l.Mains) g += k; else r += k;
        }
        float ao = 1; var c = Cell(v + n * .05f); float ceil = RoomAt(c.X, c.Y).Ceil;
        if (Mathf.Abs(n.Y) > .7f)
        {
            foreach (var o in new[] { new Vector3(.3f, 0, .3f), new Vector3(-.3f, 0, .3f), new Vector3(.3f, 0, -.3f), new Vector3(-.3f, 0, -.3f) })
            { var q = Cell(v + o); if (Wall(q.X, q.Y)) { ao = .62f; break; } }
        }
        else if (v.Y < .25f || v.Y > ceil - .1f) ao = .62f;
        return new Color(MathF.Min(r, 1), MathF.Min(g, 1), ao);
    }

    static bool Sees(Vector3 a, Vector3 b)
    {
        int n = Mathf.CeilToInt(a.DistanceTo(b) / .3f);
        for (int i = 1; i < n; i++)
        {
            var p = a.Lerp(b, (float)i / n); var c = Cell(p); char ch = At(c.X, c.Y);
            if (ch is '#' or 'P' || IsDoor(ch) || ch == 'T' && p.Y < 2.1f) return false;
        }
        return true;
    }

    public static ShaderMaterial Surface(Texture2D tex, float emit = 0)
    {
        var m = new ShaderMaterial { Shader = GD.Load<Shader>("res://games/horror/surface.gdshader") };
        m.SetShaderParameter("tex", tex); m.SetShaderParameter("emit", emit);
        return m;
    }

    void AddLamp(float x, float y, float z, float power, float reach, bool mains) => _lamps.Add(new Lamp { At = new Vector3(x, y, z), Power = power, Reach = reach, Mains = mains });

    public void Build()
    {
        foreach (var (k, t) in Tex.All()) Mats[k] = Surface(t);
        foreach (char ch in new[] { '1', '2', '3', 'c' }) { Mats["low" + ch] = Surface((Texture2D)Mats["low"].GetShaderParameter("tex")); _floodNodes[ch] = new(); }
        Mats["bulb"] = Surface((Texture2D)Mats["paint"].GetShaderParameter("tex")); Mats["bulb"].SetShaderParameter("tint", new Vector3(1f, .75f, .4f));
        Mats["bulbdim"] = Surface((Texture2D)Mats["paint"].GetShaderParameter("tex"), .55f); Mats["bulbdim"].SetShaderParameter("tint", new Vector3(.6f, 1f, .9f));
        Mats["red"] = Surface((Texture2D)Mats["paint"].GetShaderParameter("tex"), .12f); Mats["red"].SetShaderParameter("tint", new Vector3(.75f, .14f, .1f));
        Mats["dark"] = Surface((Texture2D)Mats["paint"].GetShaderParameter("tex")); Mats["dark"].SetShaderParameter("tint", new Vector3(.14f, .15f, .16f));
        Mats["paper"] = Surface((Texture2D)Mats["paint"].GetShaderParameter("tex"), .05f);
        Mats["beige"] = Surface((Texture2D)Mats["paint"].GetShaderParameter("tex")); Mats["beige"].SetShaderParameter("tint", new Vector3(.95f, .88f, .68f));

        // office, switch room, gallery
        AddLamp(7, 2.5f, 44, 1.1f, 9, false); AddLamp(7, 2.5f, 19, .8f, 7, false);
        AddLamp(5.3f, 2.6f, 34, .6f, 7, false); AddLamp(6, 2.6f, 25, .55f, 7, false); AddLamp(15.5f, 2.6f, 27, .55f, 7, false);
        AddLamp(7, 2.7f, 30, 1, 8, true); AddLamp(11, 2.7f, 27, 1, 8, true); AddLamp(4, 2.6f, 19, 1, 7, true);
        // hall
        AddLamp(31, 5.2f, 27, .5f, 14, false); AddLamp(31, 5f, 27, 1.2f, 15, true); AddLamp(23, 4.6f, 24, .8f, 9, true); AddLamp(39, 4.6f, 30, .8f, 9, true);
        // settling room, filter hall and its corridor
        AddLamp(31, 4f, 15, .6f, 9, false); AddLamp(31, 4f, 3, .5f, 8, false); AddLamp(23, 4f, 8, 1, 10, true); AddLamp(39, 4f, 8, 1, 10, true); AddLamp(31, 4f, 4, .8f, 8, true);
        AddLamp(47, 2.4f, 22, .6f, 7, false); AddLamp(47, 3.7f, 13, .8f, 10, true); AddLamp(54, 3.7f, 9, .8f, 9, true); AddLamp(63, 3.7f, 4, 1, 9, true); AddLamp(64, 3.7f, 14, .5f, 7, false);
        // culvert: hardly anything
        AddLamp(31, 2.2f, 38, .6f, 6, false); AddLamp(19, 2.2f, 44.8f, .7f, 6, false); AddLamp(23, 2.2f, 39, .5f, 5, false); AddLamp(27, 2.2f, 49, .5f, 6, false); AddLamp(27, 2.2f, 43, .8f, 7, true); AddLamp(35, 2.2f, 45, .5f, 5, true);
        // the way out and the cellar
        AddLamp(41, 2.2f, 37, .7f, 7, false); AddLamp(49, 2.2f, 38, .6f, 6, false); AddLamp(54, 2.3f, 43, 1, 8, true); AddLamp(49, 1.6f, 47.6f, .8f, 5, false);

        var b = new Builder(Light);
        var low = new Dictionary<char, Builder>(); foreach (char ch in _floodNodes.Keys) low[ch] = new Builder(Light);
        var waterB = new Builder(Light);
        for (int r = 0; r < H; r++) for (int c = 0; c < W; c++) BuildCell(b, low, waterB, c, r);
        Furnish(b);
        foreach (var l in _lamps) if (l.At.Y > 2f)
        {
            float ceil = RoomAt(Cell(l.At).X, Cell(l.At).Y).Ceil; string m = l.Mains ? "bulb" : "bulbdim"; float s = l.Mains ? .16f : .09f;
            b.Box("dark", new(l.At.X - .03f, l.At.Y + .1f, l.At.Z - .03f), new(l.At.X + .03f, ceil, l.At.Z + .03f), 3);
            b.Box(m, l.At - new Vector3(s, .06f, s), l.At + new Vector3(s, .1f, s), 3);
            b.Box("dark", l.At + new Vector3(-s - .06f, .1f, -s - .06f), l.At + new Vector3(s + .06f, .16f, s + .06f), 3);
        }
        Root.AddChild(b.Build(Mats, false)); Root.AddChild(b.Build(Mats, true));
        foreach (var (ch, lb) in low) { var n = lb.Build(Mats, false); _floodNodes[ch].Add(n); Root.AddChild(n); }

        Water = new ShaderMaterial { Shader = GD.Load<Shader>("res://games/horror/water.gdshader"), RenderPriority = 1 };
        Root.AddChild(waterB.Build(new() { ["water"] = Water }, false));

        foreach (var d in Doors.Values)
        {
            var db = new Builder(Light, d.Center); var q = d.Center;
            var h = d.AlongX ? new Vector3(1, 0, .09f) : new Vector3(.09f, 0, 1);
            db.Box("door", q - h + Vector3.Up * Curb, q + h + Vector3.Up * 2.4f, .8f);
            foreach (float side in new[] { -1f, 1f })
            {
                var n = (d.AlongX ? Vector3.Back : Vector3.Right) * side; var a = d.AlongX ? Vector3.Right : Vector3.Back; var m = q + n * .13f - a * .72f + Vector3.Up * 1.25f;
                db.Box("dark", m - new Vector3(.05f, .16f, .05f), m + new Vector3(.05f, .16f, .05f), 2);
            }
            Root.AddChild(d.Real = db.Build(Mats, false)); Root.AddChild(d.Mirror = db.Build(Mats, true));
        }
    }

    void BuildCell(Builder b, Dictionary<char, Builder> low, Builder water, int c, int r)
    {
        char ch = At(c, r); float x = c * 2, z = r * 2;
        if (ch == 'T')
        {   // a filter tank: a wall you can see over
            b.Sheet("rust", new(x, 2.1f, z), new(2, 0, 0), new(0, 0, 2), Vector3.Up);
            b.Sheet("ceil", new(x, RoomAt(c, r).Ceil, z), new(2, 0, 0), new(0, 0, 2), Vector3.Down);
            return;
        }
        if (Wall(c, r)) return;
        var m = RoomAt(c, r); Vector3 X = new(2, 0, 0), Z = new(0, 0, 2);
        if (IsDoor(ch))
        {
            Doors[ch] = new Door { Cell = new(c, r), AlongX = Wall(c - 1, r) && Wall(c + 1, r) };
            b.Sheet("metal", new(x, Curb, z), X, Z, Vector3.Up, .67f);
        }
        else if (ch == '.') b.Sheet(m.Floor, new(x, Curb, z), X, Z, Vector3.Up, .67f);
        else
        {
            water.Sheet("water", new(x, 0, z), X, Z, Vector3.Up);
            if (low.TryGetValue(ch, out var lb)) lb.Sheet("low" + ch, new(x, .006f, z), X, Z, Vector3.Up, .67f);
        }
        b.Sheet("ceil", new(x, m.Ceil, z), X, Z, Vector3.Down);
        foreach (var f in Four)
        {
            int nc = c + f.X, nr = r + f.Y; char nh = At(nc, nr); var n = new Vector3(-f.X, 0, -f.Y);
            var o = new Vector3(f.X > 0 ? x + 2 : x, 0, f.Y > 0 ? z + 2 : z); var a = f.X != 0 ? Z : X;
            if (nh == 'T') { b.Sheet("rust", o, a, Vector3.Up * 2.1f, n); }
            else if (Wall(nc, nr))
            {
                if (nh == 'P') b.Sheet("conc", o, a, Vector3.Up * m.Ceil, n);
                else if (m.Wall == "tile" || m.Wall == "plaster" && r < 20) { b.Sheet("tile", o, a, Vector3.Up * 2, n); b.Sheet("plaster", o + Vector3.Up * 2, a, Vector3.Up * (m.Ceil - 2), n); }
                else b.Sheet(m.Wall, o, a, Vector3.Up * m.Ceil, n);
            }
            else
            {
                float other = RoomAt(nc, nr).Ceil;
                if (other < m.Ceil - .01f) b.Sheet(m.Wall == "metal" ? "brick" : m.Wall, o + Vector3.Up * other, a, Vector3.Up * (m.Ceil - other), n);
                if (Raised(ch) && !Raised(nh))
                {   // the painted edge that says: dry
                    b.Sheet("edge", o, a, Vector3.Up * Curb, -n);
                    b.Sheet("edge", o + Vector3.Up * (Curb + .004f) + n * (f.X + f.Y > 0 ? .16f : 0), a, new Vector3(Math.Abs(f.X), 0, Math.Abs(f.Y)) * .16f, Vector3.Up);
                }
            }
        }
    }

    void Solid(float x0, float z0, float x1, float z1) => Solids.Add(new Rect2(x0, z0, x1 - x0, z1 - z0));

    void Pump(Builder b, float x, float z)
    {
        b.Tube("metal", new(x, .2f, z), new(x, .5f, z), .72f, .72f, 10); b.Tube("rust", new(x, .5f, z), new(x, 1.7f, z), .5f, .5f, 10);
        b.Tube("metal", new(x, 1.7f, z), new(x, 1.95f, z), .62f, .3f, 10); b.Tube("metal", new(x, 1.9f, z), new(x, 5.6f, z), .16f, .16f, 8, false);
        b.Tube("metal", new(x, 1.1f, z - .85f), new(x, 1.1f, z + .85f), .2f, .2f, 8); b.Box("red", new(x - .06f, 1.25f, z + .5f), new(x + .06f, 1.4f, z + .56f));
        Solid(x - .62f, z - .75f, x + .62f, z + .75f);
    }

    /// A valve wheel standing off a wall; it turns, so it is its own piece.
    void Wheel(Builder b, Vector3 at, Vector3 n)
    {
        b.Tube("rust", at - n * .34f, at, .07f, .07f, 6); b.Tube("metal", at - n * .3f - Vector3.Up * 1.1f, at - n * .3f + Vector3.Up * 1.6f, .15f, .15f, 8);
        b.Box("metal", at - n * .3f - new Vector3(.24f, .24f, .24f), at - n * .3f + new Vector3(.24f, .24f, .24f));
        var pair = new Node3D { Position = at }; Root.AddChild(pair);
        var w = new Builder(Light, at); var u = Vector3.Up; var s = u.Cross(n);
        for (int i = 0; i < 10; i++)
        {
            float a0 = i * Mathf.Tau / 10, a1 = (i + 1) * Mathf.Tau / 10;
            w.Tube("red", at + (u * MathF.Cos(a0) + s * MathF.Sin(a0)) * .34f, at + (u * MathF.Cos(a1) + s * MathF.Sin(a1)) * .34f, .035f, .035f, 5, false);
            if (i % 2 == 0) w.Tube("red", at, at + (u * MathF.Cos(a0) + s * MathF.Sin(a0)) * .34f, .022f, .022f, 4, false);
        }
        var node = w.Build(Mats, false); node.Position = Vector3.Zero; pair.AddChild(node); Wheels.Add(pair);
        pair.SetMeta("axis", n);
    }

    public Node3D LeverArm;
    void Lever(Vector3 at)
    {
        var l = new Builder(Light, at); l.Box("metal", at + new Vector3(-.03f, 0, 0), at + new Vector3(.03f, .3f, .05f)); l.Box("red", at + new Vector3(-.09f, .28f, -.01f), at + new Vector3(.09f, .36f, .09f));
        Root.AddChild(LeverArm = l.Build(Mats, false));
    }

    void Desk(Builder b, float x0, float z0, float x1, float z1, float foot = .2f)
    {
        b.Box("wood", new(x0, .9f, z0), new(x1, .98f, z1));
        foreach (var (x, z) in new[] { (x0, z0), (x1 - .1f, z0), (x0, z1 - .1f), (x1 - .1f, z1 - .1f) }) b.Box("wood", new(x, foot, z), new(x + .1f, .9f, z + .1f));
        Solid(x0, z0, x1, z1);
    }

    static readonly Color Ink = new(.09f, .10f, .10f), Card = new(.86f, .82f, .66f), Enamel = new(.10f, .22f, .24f), Bone = new(.88f, .92f, .80f);
    static readonly Color ScreenBack = new(.02f, .07f, .05f), ScreenInk = new(.45f, .85f, .45f);
    readonly List<ShaderMaterial> Consoles = new();
    int _sign;

    public void ConsoleText(params string[] lines)
    {
        var t = Tex.Sign(lines, 66, 50, ScreenBack, ScreenInk, 1, false);
        foreach (var m in Consoles) m.SetShaderParameter("tex", t);
    }

    /// A lettered plate flat on something, facing n.
    public ShaderMaterial Plate(Builder b, string[] text, Vector3 mid, Vector3 n, float w, float h, int pw, int ph, Color back, Color ink, int size = 1, float emit = .10f)
    {
        string k = "sign" + _sign++; Mats[k] = Surface(Tex.Sign(text, pw, ph, back, ink, size), emit);
        var a = Vector3.Up.Cross(n);
        b.Sheet(k, mid - a * w / 2 - Vector3.Up * h / 2, a * w, Vector3.Up * h, n, 1, true);
        return Mats[k];
    }

    void Furnish(Builder b)
    {
        // Office: desk, lockers, board with the gate key, a chair somebody pushed back.
        Desk(b, 2.05f, 42, 3, 46);
        b.Box("paper", new(2.35f, .98f, 44.7f), new(2.8f, 1.02f, 45.3f)); b.Box("dark", new(2.33f, .98f, 44.68f), new(2.82f, 1f, 45.32f));
        b.Box("beige", new(2.2f, .98f, 43.9f), new(2.5f, 1.12f, 44.2f)); // phone
        b.Tube("dark", new(2.35f, 1.15f, 43.85f), new(2.35f, 1.15f, 44.25f), .035f, .035f, 5);
        for (int i = 0; i < 4; i++) { b.Box("metal", new(9 + i * .7f, .2f, 49.4f), new(9.66f + i * .7f, 2.1f, 49.98f)); b.Box("dark", new(9.1f + i * .7f, 1.7f, 49.38f), new(9.5f + i * .7f, 1.74f, 49.4f)); }
        Solid(9, 49.35f, 11.8f, 50);
        b.Box("wood", new(3.9f, .62f, 44.2f), new(4.4f, .67f, 44.7f)); b.Box("wood", new(4.36f, .67f, 44.2f), new(4.42f, 1.15f, 44.7f)); foreach (float x in new[] { 3.92f, 4.33f }) foreach (float z in new[] { 44.22f, 44.63f }) b.Box("wood", new(x, .2f, z), new(x + .05f, .62f, z + .05f));
        Solid(3.9f, 44.2f, 4.42f, 44.7f);
        b.Box("wood", new(9.2f, 1.1f, 40), new(11.4f, 2.1f, 40.05f));
        Plate(b, new[] { "ALL KEEPERS", "", "1. LOOK DOWN.", "2. GO SOFTLY.", "3. STAND STILL." }, new(9.8f, 1.6f, 40.06f), Vector3.Back, .95f, .8f, 96, 60, Card, Ink);
        Plate(b, new[] { "NIGHTS", "ORRIN", "ORRIN", "ORRIN", "YOU" }, new(10.8f, 1.72f, 40.06f), Vector3.Back, .6f, .6f, 48, 52, Card, Ink);
        Plate(b, new[] { "GALLERY" }, new(7, 2.6f, 40.04f), Vector3.Back, 1, .24f, 56, 13, Enamel, Bone);
        // Gallery: ribs, pipes along the walls.
        for (int i = 0; i < 4; i++) { float z = 26 + i * 4f; b.Box("brick", new(4, 2.6f, z - .2f), new(10, 3, z + .2f)); b.Box("brick", new(4, 0, z - .2f), new(4.25f, 2.6f, z + .2f)); }
        for (int i = 0; i < 2; i++) b.Box("brick", new(12 + i * 4, 2.6f, 24), new(12.4f + i * 4, 3, 30));
        for (int i = 0; i < 4; i++) Solid(4, 26 + i * 4 - .2f, 4.25f, 26 + i * 4 + .2f);
        b.Tube("rust", new(9.8f, 2.2f, 30), new(9.8f, 2.2f, 38), .13f, .13f, 7, false); b.Tube("metal", new(9.82f, 1.85f, 30), new(9.82f, 1.85f, 38), .08f, .08f, 6, false);
        b.Tube("rust", new(4, 2.35f, 24.2f), new(18, 2.35f, 24.2f), .13f, .13f, 7, false);
        Plate(b, new[] { "SWITCH ROOM" }, new(7, 2.62f, 24.04f), Vector3.Back, 1.3f, .24f, 72, 13, Enamel, Bone);
        Plate(b, new[] { "PUMP HALL" }, new(17.96f, 2.62f, 27), Vector3.Left, 1.2f, .24f, 62, 13, Enamel, Bone);
        // Switch room: panel with the main lever, a cupboard, a bench.
        b.Box("metal", new(6, .9f, 16), new(8, 2.2f, 16.16f)); b.Box("dark", new(6.85f, 1.15f, 16.16f), new(7.15f, 1.85f, 16.2f)); Lever(new(7, 1.5f, 16.2f));
        for (int i = 0; i < 3; i++) { b.Box("dark", new(6.12f + i * .22f, 1.9f, 16.16f), new(6.28f + i * .22f, 2.05f, 16.18f)); b.Box("bulb", new(7.3f + i * .22f, 1.9f, 16.16f), new(7.42f + i * .22f, 2.02f, 16.2f)); }
        b.Tube("metal", new(6.4f, 2.2f, 16.1f), new(6.4f, 2.8f, 16.1f), .05f, .05f, 5); b.Tube("metal", new(7.6f, 2.2f, 16.1f), new(7.6f, 2.8f, 16.1f), .05f, .05f, 5);
        Desk(b, 10.4f, 16.1f, 11.95f, 17); b.Box("paper", new(10.9f, .98f, 16.4f), new(11.25f, 1f, 16.85f));
        b.Box("metal", new(2.02f, .2f, 16.6f), new(2.6f, 2f, 18.4f)); Solid(2, 16.6f, 2.6f, 18.4f);
        // Pump hall.
        Pump(b, 27, 25); Pump(b, 35, 25); Pump(b, 27, 29); Pump(b, 35, 29);
        b.Tube("rust", new(20.3f, 3.6f, 20.4f), new(41.7f, 3.6f, 20.4f), .22f, .22f, 8, false); b.Tube("rust", new(20.3f, 3.6f, 33.6f), new(41.7f, 3.6f, 33.6f), .22f, .22f, 8, false);
        foreach (float x in new[] { 27f, 35f }) b.Tube("rust", new(x, 4.6f, 20.2f), new(x, 4.6f, 33.8f), .18f, .18f, 8, false);
        b.Box("beige", new(30.45f, .2f, 26.65f), new(31.55f, 1.05f, 27.35f)); b.Box("beige", new(30.6f, 1.05f, 26.7f), new(31.4f, 1.75f, 27.3f)); b.Box("dark", new(30.5f, 1.05f, 26.68f), new(31.5f, 1.1f, 27.32f));
        Solid(30.45f, 26.6f, 31.55f, 27.4f);
        foreach (var n in new[] { Vector3.Forward, Vector3.Back })
            Consoles.Add(Plate(b, new[] { "" }, new(31, 1.42f, 27 + n.Z * .31f), n, .66f, .5f, 66, 50, ScreenBack, ScreenInk, 1, .8f));
        Plate(b, new[] { "SETTLING" }, new(31, 2.95f, 20.04f), Vector3.Back, 3.4f, .85f, 56, 14, Enamel, Bone, 1, .22f);
        Plate(b, new[] { "FILTERS" }, new(41.96f, 2.95f, 27), Vector3.Left, 3.4f, .85f, 56, 14, Enamel, Bone, 1, .22f);
        Plate(b, new[] { "CULVERT" }, new(31, 2.95f, 33.96f), Vector3.Forward, 3.4f, .85f, 56, 14, Enamel, Bone, 1, .22f);
        Plate(b, new[] { "OUTLET 4" }, new(39, 2.95f, 33.96f), Vector3.Forward, 3.4f, .85f, 56, 14, new Color(.42f, .08f, .06f), Bone, 1, .22f);
        Plate(b, new[] { "GALLERY" }, new(20.04f, 2.95f, 27), Vector3.Right, 3.4f, .85f, 56, 14, Enamel, Bone, 1, .22f);
        // Sluices.
        Wheel(b, new(31, 1.35f, 2.45f), Vector3.Back); Wheel(b, new(63, 1.35f, 2.45f), Vector3.Back); Wheel(b, new(19.55f, 1.35f, 45), Vector3.Left);
        foreach (var (at, n) in new[] { (new Vector3(29.8f, 1.5f, 2.03f), Vector3.Back), (new Vector3(61.8f, 1.5f, 2.03f), Vector3.Back), (new Vector3(16.03f, 1.5f, 44.5f), Vector3.Right) }) Plate(b, new[] { "SHIFT", "NOTE" }, at, n, .34f, .3f, 34, 28, Card, Ink);
        // Settling room: a gantry pipe and hanging chains, one of them moving in no wind at all.
        b.Tube("rust", new(20.2f, 3.4f, 9), new(41.8f, 3.4f, 9), .16f, .16f, 7, false);
        foreach (var (x, z) in new[] { (26f, 6f), (36f, 5f), (33f, 12f), (23f, 11.5f) }) b.Box("dark", new(x - .025f, 1.6f, z - .025f), new(x + .025f, 4.4f, z + .025f));
        // Filter hall: pipes over the tanks.
        foreach (float z in new[] { 6f, 12f }) b.Tube("metal", new(44.2f, 2.9f, z), new(65.8f, 2.9f, z), .14f, .14f, 7, false);
        foreach (float x in new[] { 48f, 56f }) foreach (float z in new[] { 6f, 12f }) b.Tube("metal", new(x, 2.1f, z), new(x, 2.9f, z), .1f, .1f, 6, false);
        // Culvert: one pipe that leads to the third sluice.
        b.Tube("rust", new(16.2f, 2.05f, 38.25f), new(35.8f, 2.05f, 38.25f), .12f, .12f, 6, false); b.Tube("rust", new(16.25f, 2.05f, 38.2f), new(16.25f, 2.05f, 49.8f), .12f, .12f, 6, false);
        Plate(b, new[] { "SLUICE 3", "<---" }, new(29, 1.5f, 38.03f), Vector3.Back, .8f, .4f, 56, 26, Enamel, Bone, 1, .2f);
        // The cellar. A desk, a chair, a machine left running, boxes, and stairs up to a door with light under it.
        Desk(b, 47.6f, 48.7f, 51, 49.95f, 0);
        b.Box("beige", new(48.9f, .98f, 49f), new(49.7f, 1.12f, 49.7f)); b.Box("beige", new(48.95f, 1.14f, 49.02f), new(49.65f, 1.72f, 49.7f)); b.Box("beige", new(48.85f, .98f, 48.75f), new(49.75f, 1.01f, 48.95f));
        Mats["screen"] = Surface(Tex.Sign(new[] { "LOW WATER", "", "PRESS", "ANY KEY" }, 64, 50, new Color(.03f, .08f, .09f), new Color(.70f, .95f, .75f), 1, false), 1.1f);
        b.Sheet("screen", new(49.58f, 1.2f, 49.01f), new(-.56f, 0, 0), new(0, .45f, 0), Vector3.Forward, 1, true);
        b.Box("dark", new(49.05f, .62f, 47.5f), new(49.55f, .68f, 48f)); b.Box("dark", new(49.05f, .68f, 47.45f), new(49.55f, .76f, 47.51f)); b.Tube("dark", new(49.3f, .1f, 47.75f), new(49.3f, .62f, 47.75f), .04f, .04f, 5); b.Box("dark", new(49f, 0, 47.7f), new(49.6f, .08f, 47.8f)); b.Box("dark", new(49.25f, 0, 47.45f), new(49.35f, .08f, 48.05f));
        Solid(49.05f, 47.45f, 49.55f, 48f);
        foreach (var (x, z, s) in new[] { (44.6f, 41f, .7f), (44.5f, 42.2f, .55f), (45.2f, 49.2f, .7f), (55.6f, 49.6f, .78f) }) { b.Box("wood", new(x - s / 2, 0, z - s / 2), new(x + s / 2, s, z + s / 2)); Solid(x - s / 2, z - s / 2, x + s / 2, z + s / 2); }
        b.Box("wood", new(44.3f, .7f, 40.75f), new(44.85f, 1.2f, 41.25f));
        Plate(b, new[] { "DECORATIONS" }, new(44.96f, .4f, 41f), Vector3.Right, .6f, .2f, 70, 16, new Color(.55f, .40f, .25f), Ink);
        for (int i = 0; i < 7; i++) b.Box("wood", new(54.6f + i * .2f, 0, 42.2f), new(56f, .25f + i * .25f, 43.6f));
        Solid(54.6f, 42.2f, 56, 43.6f);
        b.Box("door", new(55.94f, 1.75f, 42.45f), new(55.99f, 2.5f, 43.35f)); b.Box("bulbdim", new(55.9f, 1.72f, 42.5f), new(55.98f, 1.76f, 43.3f));
        for (int i = 0; i < 9; i++) { var p = new Vector3(45 + i * 1.1f, 2.28f - .12f * MathF.Sin(i * 1.3f) * MathF.Sin(i * 1.3f), 49.9f); b.Box(i % 3 == 0 ? "red" : i % 3 == 1 ? "bulb" : "bulbdim", p - Vector3.One * .05f, p + Vector3.One * .05f); }
    }
}
