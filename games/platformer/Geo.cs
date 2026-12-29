using System;
using System.Collections.Generic;
using Godot;

namespace TvPlatformer;

/// <summary>The whole palette: ink blue night, cream, brass, berry, pine, ice.</summary>
public static class Pal
{
    public static readonly Color Ink = new("1b2444"), Night = new("2b3a68"), Slate = new("5d6689"), Ice = new("a9cdea"), Snow = new("eef2f7"),
        Cream = new("f4e6c8"), Brass = new("e9a93a"), Berry = new("c5353c"), Pine = new("2c705c"), PineDark = new("1d4f48"),
        Wood = new("a3653b"), WoodDark = new("6d4030"), Biscuit = new("c07c42"), Felt = new("8088ad"), Flame = new("ffc65c"), Black = new("10152b");
}

/// <summary>A small modelling kit: every mesh in the game is cut from these shapes, in code. All of it shares one material.</summary>
public sealed class Geo
{
    readonly List<Vector3> v = new(), n = new();
    readonly List<Color> c = new();
    readonly List<Vector2> uv = new();
    public Transform3D T = Transform3D.Identity;
    public float Metal, Glow;
    public int Count => v.Count;

    static ShaderMaterial toy, ghost;
    public static ShaderMaterial Toy => toy ??= Mat("toy");
    public static ShaderMaterial Ghost => ghost ??= Mat("ghost");
    public static ShaderMaterial Mat(string shader) => new() { Shader = GD.Load<Shader>($"res://games/platformer/shaders/{shader}.gdshader") };
    public static void Release() { toy = ghost = null; }

    public Geo At(Vector3 p, float yaw = 0, float scale = 1) { T = new Transform3D(new Basis(Vector3.Up, yaw).Scaled(Vector3.One * scale), p); return this; }
    public Geo At(Transform3D t) { T = t; return this; }
    public Geo Mt(float metal = 0, float glow = 0) { Metal = metal; Glow = glow; return this; }

    public void Tri(Vector3 a, Vector3 b, Vector3 d, Vector3 na, Vector3 nb, Vector3 nd, Color col)
    {
        if ((b - a).Cross(d - a).Dot(na + nb + nd) > 0) { (b, d) = (d, b); (nb, nd) = (nd, nb); }   // Godot's front is clockwise
        V(a, na, col); V(b, nb, col); V(d, nd, col);
    }
    void V(Vector3 p, Vector3 nn, Color col)
    {
        v.Add(T * p); n.Add((T.Basis * nn).Normalized()); c.Add(col); uv.Add(new Vector2(Metal, Glow));
    }
    public void Quad(Vector3 a, Vector3 b, Vector3 d, Vector3 e, Vector3 nn, Color col) { Tri(a, b, d, nn, nn, nn, col); Tri(a, d, e, nn, nn, nn, col); }

    /// <summary>A block with sanded edges (the edges are a little lighter, like worn paint).</summary>
    public Geo Box(Vector3 at, Vector3 size, Color col, float bevel = 0.08f)
    {
        var h = size / 2; float b = Mathf.Min(bevel, Mathf.Min(h.X, Mathf.Min(h.Y, h.Z)) * 0.8f);
        var worn = col.Lerp(Pal.Cream, 0.16f);
        Vector3 X(int x, int y, int z) => at + new Vector3(x * h.X, y * (h.Y - b), z * (h.Z - b));
        Vector3 Y(int x, int y, int z) => at + new Vector3(x * (h.X - b), y * h.Y, z * (h.Z - b));
        Vector3 Z(int x, int y, int z) => at + new Vector3(x * (h.X - b), y * (h.Y - b), z * h.Z);
        for (int s = -1; s <= 1; s += 2)
        {
            Quad(X(s, -1, -1), X(s, 1, -1), X(s, 1, 1), X(s, -1, 1), new Vector3(s, 0, 0), col);
            Quad(Y(-1, s, -1), Y(1, s, -1), Y(1, s, 1), Y(-1, s, 1), new Vector3(0, s, 0), col);
            Quad(Z(-1, -1, s), Z(1, -1, s), Z(1, 1, s), Z(-1, 1, s), new Vector3(0, 0, s), col);
            for (int t = -1; t <= 1; t += 2)
            {
                Quad(X(s, t, -1), X(s, t, 1), Y(s, t, 1), Y(s, t, -1), new Vector3(s, t, 0).Normalized(), worn);
                Quad(X(s, -1, t), X(s, 1, t), Z(s, 1, t), Z(s, -1, t), new Vector3(s, 0, t).Normalized(), worn);
                Quad(Y(-1, s, t), Y(1, s, t), Z(1, s, t), Z(-1, s, t), new Vector3(0, s, t).Normalized(), worn);
                for (int u = -1; u <= 1; u += 2)
                {
                    var nn = new Vector3(s, t, u).Normalized();
                    Tri(X(s, t, u), Y(s, t, u), Z(s, t, u), nn, nn, nn, worn);
                }
            }
        }
        return this;
    }

    /// <summary>Turned on a lathe: pairs of radius and height, from bottom to top.</summary>
    public Geo Lathe(Vector3 at, Color col, int seg, params float[] rh) => Lathe(at, seg, _ => col, rh);
    public Geo Lathe(Vector3 at, int seg, Func<int, Color> col, params float[] rh)
    {
        int k = rh.Length / 2;
        var p = new Vector2[k]; for (int i = 0; i < k; i++) p[i] = new Vector2(rh[i * 2], rh[i * 2 + 1]);
        var sn = new Vector2[k - 1];
        for (int i = 0; i < k - 1; i++) { var d = p[i + 1] - p[i]; sn[i] = new Vector2(d.Y, -d.X).Normalized(); }
        Vector2 N(int seg_, int pt)
        {
            int o = pt == seg_ ? seg_ - 1 : seg_ + 1;
            return o < 0 || o >= sn.Length || sn[o].Dot(sn[seg_]) < 0.55f ? sn[seg_] : (sn[seg_] + sn[o]).Normalized();
        }
        for (int i = 0; i < k - 1; i++)
        {
            var n0 = N(i, i); var n1 = N(i, i + 1); var cc = col(i);
            for (int s = 0; s < seg; s++)
            {
                float a0 = Mathf.Tau * s / seg, a1 = Mathf.Tau * (s + 1) / seg;
                Vector3 D(float a, Vector2 q) => new(Mathf.Sin(a) * q.X, q.Y, Mathf.Cos(a) * q.X);
                Vector3 p00 = at + D(a0, p[i]), p10 = at + D(a1, p[i]), p01 = at + D(a0, p[i + 1]), p11 = at + D(a1, p[i + 1]);
                if (p[i].X > 0.0001f) Tri(p00, p10, p11, D(a0, n0), D(a1, n0), D(a1, n1), cc);
                if (p[i + 1].X > 0.0001f) Tri(p00, p11, p01, D(a0, n0), D(a1, n1), D(a0, n1), cc);
            }
        }
        return this;
    }

    public Geo Drum(Vector3 bottom, float r, float h, Color col, int seg = 24, float bevel = 0.08f)
    {
        float b = Mathf.Min(bevel, Mathf.Min(r, h / 2) * 0.8f);
        var worn = col.Lerp(Pal.Cream, 0.16f);
        return Lathe(bottom, seg, i => i is 1 or 3 ? worn : col, 0, 0, r - b, 0, r, b, r, h - b, r - b, h, 0, h);
    }

    public Geo Ball(Vector3 at, Vector3 r, Color col, int seg = 16)
    {
        var keep = T;
        T = T * new Transform3D(Basis.FromScale(r), at);
        int k = seg / 2; var rh = new float[(k + 1) * 2];
        for (int i = 0; i <= k; i++) { float a = Mathf.Pi * i / k; rh[i * 2] = i == 0 || i == k ? 0 : Mathf.Sin(a); rh[i * 2 + 1] = -Mathf.Cos(a); }
        Lathe(Vector3.Zero, col, seg, rh);
        T = keep;
        return this;
    }

    public Geo Rod(Vector3 a, Vector3 b, float r, Color col, int seg = 8)
    {
        var keep = T; var d = b - a; float len = d.Length(); var y = d / len;
        var x = (Mathf.Abs(y.Y) > 0.9f ? Vector3.Right : Vector3.Up).Cross(y).Normalized();
        T = T * new Transform3D(new Basis(x, y, x.Cross(y)), a);
        Lathe(Vector3.Zero, col, seg, 0, 0, r, 0, r, len, 0, len);
        T = keep;
        return this;
    }

    /// <summary>Part of a ring in the XY plane.</summary>
    public Geo Arc(Vector3 at, float R, float r, float a0, float a1, Color col, int seg = 16, int ring = 8)
    {
        for (int i = 0; i < seg; i++)
            for (int j = 0; j < ring; j++)
            {
                (Vector3 p, Vector3 q) P(int s, int t)
                {
                    float a = Mathf.Lerp(a0, a1, s / (float)seg), b = Mathf.Tau * t / ring;
                    var o = new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0); var nn = o * Mathf.Cos(b) + Vector3.Back * Mathf.Sin(b);
                    return (at + o * R + nn * r, nn);
                }
                var (a_, na) = P(i, j); var (b_, nb) = P(i + 1, j); var (c_, nc) = P(i + 1, j + 1); var (d_, nd) = P(i, j + 1);
                Tri(a_, b_, c_, na, nb, nc, col); Tri(a_, c_, d_, na, nc, nd, col);
            }
        return this;
    }

    /// <summary>A cookie-cutter shape lying flat; the outline is a list of points around the middle.</summary>
    public Geo Cut(Vector3 at, Vector2[] o, float y0, float y1, Color col, float bevel = 0.08f, bool smooth = false, Func<int, float> bottom = null)
    {
        int k = o.Length; var worn = col.Lerp(Pal.Cream, 0.14f);
        var en = new Vector2[k];
        for (int i = 0; i < k; i++) { var d = o[(i + 1) % k] - o[i]; var q = new Vector2(d.Y, -d.X).Normalized(); en[i] = q.Dot(o[i] + o[(i + 1) % k]) < 0 ? -q : q; }
        Vector2 Vn(int i) => (en[(i + k - 1) % k] + en[i % k]).Normalized();
        Vector3 L(Vector2 q, float y) => at + new Vector3(q.X, y, q.Y);
        Vector3 D(Vector2 q, float y = 0) => new Vector3(q.X, y, q.Y).Normalized();
        for (int i = 0; i < k; i++)
        {
            int j = (i + 1) % k;
            Vector2 a = o[i], b = o[j], ai = a - Vn(i) * bevel, bi = b - Vn(j) * bevel;
            Vector2 na = smooth ? Vn(i) : en[i], nb = smooth ? Vn(j) : en[i];
            float ya = bottom?.Invoke(i) ?? y0, yb = bottom?.Invoke(j) ?? y0;
            Tri(L(Vector2.Zero, y1), L(ai, y1), L(bi, y1), Vector3.Up, Vector3.Up, Vector3.Up, col);
            Vector3 ta = smooth ? Vector3.Up : D(na, 1), tb = smooth ? Vector3.Up : D(nb, 1), sa = smooth ? D(na) : ta, sb = smooth ? D(nb) : tb;
            Tri(L(ai, y1), L(bi, y1), L(b, y1 - bevel), ta, tb, sb, worn); Tri(L(ai, y1), L(b, y1 - bevel), L(a, y1 - bevel), ta, sb, sa, worn);
            Tri(L(a, y1 - bevel), L(b, y1 - bevel), L(b, yb), D(na), D(nb), D(nb), col); Tri(L(a, y1 - bevel), L(b, yb), L(a, ya), D(na), D(nb), D(na), col);
            if (bottom == null) Tri(L(Vector2.Zero, y0), L(a, y0), L(b, y0), Vector3.Down, Vector3.Down, Vector3.Down, col);
        }
        return this;
    }

    /// <summary>Snow lying on something flat, hanging over its edge in soft lobes. hz = 0 makes it round with radius hx.</summary>
    public Geo SnowCap(Vector3 at, float hx, float hz, int seed, Color? col = null)
    {
        var pts = new List<Vector2>();
        if (hz <= 0) { int k = Math.Max(14, (int)(hx * 9)); for (int i = 0; i < k; i++) { float a = Mathf.Tau * i / k; pts.Add(new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * (hx + 0.06f + 0.05f * Mathf.Sin(i * 2.1f + seed))); } }
        else
        {
            void Edge(Vector2 a, Vector2 b)
            {
                int k = Math.Max(2, (int)(a.DistanceTo(b) / 0.45f)); var o = new Vector2(b.Y - a.Y, a.X - b.X).Normalized();
                for (int i = 0; i < k; i++) { float f = (i + 0.5f) / k; pts.Add(a.Lerp(b, f) + o * (0.07f + 0.05f * Mathf.Sin(pts.Count * 2.3f + seed))); }
            }
            Edge(new(-hx, -hz), new(hx, -hz)); Edge(new(hx, -hz), new(hx, hz)); Edge(new(hx, hz), new(-hx, hz)); Edge(new(-hx, hz), new(-hx, -hz));
        }
        return Cut(at, pts.ToArray(), 0, 0.03f, col ?? Pal.Snow, 0.1f, true, i => -0.2f - 0.2f * Mathf.Abs(Mathf.Sin(i * 1.7f + seed)) - 0.1f * Mathf.Sin(i * 0.6f + seed * 2));
    }

    public static Vector2[] Scallop(float r, int lobes, float depth)
    {
        int k = lobes * 6; var o = new Vector2[k];
        for (int i = 0; i < k; i++) { float a = Mathf.Tau * i / k; o[i] = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * (r - depth + depth * Mathf.Abs(Mathf.Cos(a * lobes / 2f)) * 1f); }
        return o;
    }
    public static Vector2[] Cog(float r, int teeth, float depth)
    {
        var o = new Vector2[teeth * 4];
        for (int i = 0; i < teeth; i++)
        {
            float a = Mathf.Tau * i / teeth, s = Mathf.Tau / teeth; float[] f = { 0, 0.12f, 0.5f, 0.62f }, q = { r - depth, r, r, r - depth };
            for (int j = 0; j < 4; j++) o[i * 4 + j] = new Vector2(Mathf.Cos(a + s * f[j]), Mathf.Sin(a + s * f[j])) * q[j];
        }
        return o;
    }
    public static Vector2[] Rect(float hx, float hz) => new Vector2[] { new(-hx, -hz), new(hx, -hz), new(hx, hz), new(-hx, hz) };

    public ArrayMesh Mesh(Material mat = null)
    {
        var a = new Godot.Collections.Array(); a.Resize((int)Godot.Mesh.ArrayType.Max);
        a[(int)Godot.Mesh.ArrayType.Vertex] = v.ToArray(); a[(int)Godot.Mesh.ArrayType.Normal] = n.ToArray();
        a[(int)Godot.Mesh.ArrayType.Color] = c.ToArray(); a[(int)Godot.Mesh.ArrayType.TexUV] = uv.ToArray();
        var m = new ArrayMesh();
        if (v.Count == 0) return m;
        m.AddSurfaceFromArrays(Godot.Mesh.PrimitiveType.Triangles, a);
        m.SurfaceSetMaterial(0, mat ?? Toy);
        return m;
    }
    public MeshInstance3D Node(Material mat = null, bool shadow = true) => new() { Mesh = Mesh(mat), CastShadow = shadow ? GeometryInstance3D.ShadowCastingSetting.On : GeometryInstance3D.ShadowCastingSetting.Off };

    // ---- things that several scenes share ----

    public Geo Fir(Vector3 at, float h, int seed, bool snow = true)
    {
        Drum(at, h * 0.06f, h * 0.2f, Pal.WoodDark, 8, 0.02f);
        for (int i = 0; i < 4; i++)
        {
            float r = h * (0.32f - i * 0.065f), y = h * (0.14f + i * 0.2f), t = h * 0.3f;
            var g = (i + seed) % 2 == 0 ? Pal.Pine : Pal.PineDark;
            Lathe(at, g, 10, 0, y + h * 0.03f, r, y, r * 0.96f, y + h * 0.03f, i == 3 ? 0 : r * 0.3f, y + t);
            if (snow) Lathe(at, Pal.Snow, 10, r * 0.72f, y + h * 0.105f, r * 0.66f, y + h * 0.15f, i == 3 ? 0 : r * 0.3f, y + t + h * 0.015f);
        }
        return this;
    }

    public Geo House(Transform3D at, Vector3 s, Color wall, Color roof, bool lit, bool snow = true)
    {
        var keep = T; T = T * at; float m = Metal, gl = Glow;
        Box(new Vector3(0, s.Y / 2, 0), s, wall, 0.06f * s.X);
        float hx = s.X * 0.62f, hz = s.Z * 0.58f, y = s.Y, t = s.X * 0.62f;
        // the roof: two slabs and the gables between them
        Tri(new(-s.X / 2, y, s.Z / 2), new(s.X / 2, y, s.Z / 2), new(0, y + t * 0.86f, s.Z / 2), Vector3.Back, Vector3.Back, Vector3.Back, wall);
        Tri(new(-s.X / 2, y, -s.Z / 2), new(s.X / 2, y, -s.Z / 2), new(0, y + t * 0.86f, -s.Z / 2), Vector3.Forward, Vector3.Forward, Vector3.Forward, wall);
        for (int i = -1; i <= 1; i += 2)
        {
            var k2 = T; float len = Mathf.Sqrt(hx * hx + t * t) * 1.02f, ang = Mathf.Atan2(t, hx);
            T = T * new Transform3D(new Basis(Vector3.Back, -i * ang), new Vector3(i * hx / 2, y + t / 2 - 0.02f, 0));
            Box(Vector3.Zero, new(len, 0.1f * s.X, hz * 2), roof, 0.03f);
            if (snow) Box(new(0, 0.08f * s.X, 0), new(len * 0.97f, 0.08f * s.X, hz * 1.94f), Pal.Snow, 0.04f * s.X);
            T = k2;
        }
        Box(new(s.X * 0.26f, y + t * 0.75f, 0), new(s.X * 0.16f, t * 0.7f, s.X * 0.16f), Pal.WoodDark, 0.02f);
        var win = lit ? Pal.Flame : Pal.Ink.Lerp(Pal.Slate, 0.35f);
        for (int side = -1; side <= 1; side += 2)
            for (int i = -1; i <= 1; i += 2)
            {
                Mt(0, lit ? 0.75f : 0);
                Box(new(i * s.X * 0.24f, s.Y * 0.62f, side * s.Z / 2), new(s.X * 0.2f, s.Y * 0.26f, 0.05f), win, 0.01f);
                Mt();
                Box(new(i * s.X * 0.24f, s.Y * 0.62f, side * (s.Z / 2 + 0.02f)), new(s.X * 0.025f, s.Y * 0.28f, 0.05f), Pal.Cream, 0.005f);
                Box(new(i * s.X * 0.24f, s.Y * 0.48f, side * (s.Z / 2 + 0.03f)), new(s.X * 0.24f, s.Y * 0.04f, 0.08f), Pal.Cream, 0.01f);
            }
        Box(new(0, s.Y * 0.2f, s.Z / 2), new(s.X * 0.18f, s.Y * 0.4f, 0.08f), Pal.Berry, 0.02f);
        T = keep; Metal = m; Glow = gl;
        return this;
    }

    public Geo Bauble(Vector3 at, float r, Color col)
    {
        Mt(0.6f).Ball(at, Vector3.One * r, col, 20);
        Lathe(at, Pal.Cream, 20, r * 0.99f, -r * 0.16f, r * 1.015f, -r * 0.1f, r * 1.015f, r * 0.1f, r * 0.99f, r * 0.16f); Mt(1).Drum(at + Vector3.Up * r * 0.96f, r * 0.22f, r * 0.2f, Pal.Brass, 12, 0.02f);
        Mt().Rod(at + Vector3.Up * r * 1.15f, at + Vector3.Up * 40, 0.03f, Pal.Cream, 5);
        return this;
    }
}
