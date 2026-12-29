using System;
using System.Collections.Generic;
using Godot;

namespace BasementHorror;

public struct Lamp { public Vector3 At; public float Power, Reach; public bool Mains; }

/// <summary>Collects boxes, tubes and sheets into one mesh per material and bakes the lamps into the corners.</summary>
public class Builder
{
    class Part { public readonly List<Vector3> V = new(), N = new(); public readonly List<Vector2> U = new(); public readonly List<Color> C = new(); public readonly List<int> I = new(); }
    readonly Dictionary<string, Part> _parts = new();
    readonly Func<Vector3, Vector3, Color> _light;
    readonly Vector3 _origin;

    public Builder(Func<Vector3, Vector3, Color> light, Vector3 origin = default) { _light = light; _origin = origin; }

    Part P(string m) => _parts.TryGetValue(m, out var p) ? p : _parts[m] = new Part();

    static Vector2 WorldUv(Vector3 p, Vector3 n)
    {
        var a = n.Abs();
        return a.Y > .7f ? new Vector2(p.X, p.Z) / 2 : a.X > a.Z ? new Vector2(p.Z, -p.Y) / 2 : new Vector2(p.X, -p.Y) / 2;
    }

    int Vert(Part p, Vector3 v, Vector3 n, Vector2 uv)
    {
        p.V.Add(v - _origin); p.N.Add(n); p.U.Add(uv); p.C.Add(_light(v, n));
        return p.V.Count - 1;
    }

    /// A sheet from corner o along a and b, cut in pieces of about a meter so baked light has somewhere to land.
    public void Sheet(string mat, Vector3 o, Vector3 a, Vector3 b, Vector3 n, float cut = 1f, bool fit = false)
    {
        var p = P(mat);
        int nu = Math.Max(1, (int)MathF.Round(a.Length() / cut)), nv = Math.Max(1, (int)MathF.Round(b.Length() / cut));
        int first = p.V.Count;
        for (int j = 0; j <= nv; j++)
            for (int i = 0; i <= nu; i++)
            {
                var v = o + a * i / nu + b * j / nv;
                Vert(p, v, n, fit ? new Vector2((float)i / nu, 1 - (float)j / nv) : WorldUv(v, n));
            }
        for (int j = 0; j < nv; j++)
            for (int i = 0; i < nu; i++)
            {
                int k = first + j * (nu + 1) + i;
                p.I.AddRange(new[] { k, k + 1, k + nu + 1, k + 1, k + nu + 2, k + nu + 1 });
            }
    }

    public void Box(string mat, Vector3 min, Vector3 max, float cut = 1f)
    {
        var s = max - min; Vector3 x = new(s.X, 0, 0), y = new(0, s.Y, 0), z = new(0, 0, s.Z);
        Sheet(mat, min, x, y, Vector3.Forward, cut); Sheet(mat, min + z, x, y, Vector3.Back, cut);
        Sheet(mat, min, z, y, Vector3.Left, cut); Sheet(mat, min + x, z, y, Vector3.Right, cut);
        Sheet(mat, min + y, x, z, Vector3.Up, cut); Sheet(mat, min, x, z, Vector3.Down, cut);
    }

    /// A tube or cone from a to b; ends closed when asked.
    public void Tube(string mat, Vector3 a, Vector3 b, float ra, float rb, int seg = 8, bool caps = true, float cut = 1f)
    {
        var p = P(mat); var d = (b - a).Normalized();
        var u = Mathf.Abs(d.Y) > .9f ? Vector3.Right : Vector3.Up; u = (u - d * u.Dot(d)).Normalized(); var w = d.Cross(u);
        int rings = Math.Max(1, (int)MathF.Round((b - a).Length() / cut)), first = p.V.Count;
        for (int j = 0; j <= rings; j++)
            for (int i = 0; i <= seg; i++)
            {
                float t = i * Mathf.Tau / seg, k = (float)j / rings; var n = u * MathF.Cos(t) + w * MathF.Sin(t);
                Vert(p, a.Lerp(b, k) + n * Mathf.Lerp(ra, rb, k), n, new Vector2((float)i / seg * 2, k * (b - a).Length() / 2));
            }
        for (int j = 0; j < rings; j++)
            for (int i = 0; i < seg; i++)
            {
                int k = first + j * (seg + 1) + i;
                p.I.AddRange(new[] { k, k + 1, k + seg + 1, k + 1, k + seg + 2, k + seg + 1 });
            }
        if (!caps) return;
        foreach (var (at, r, n) in new[] { (a, ra, -d), (b, rb, d) })
        {
            if (r < .01f) continue;
            int c = Vert(p, at, n, new Vector2(.5f, .5f));
            for (int i = 0; i <= seg; i++) { float t = i * Mathf.Tau / seg; var e = u * MathF.Cos(t) + w * MathF.Sin(t); Vert(p, at + e * r, n, new Vector2(.5f, .5f) + new Vector2(MathF.Cos(t), MathF.Sin(t)) * .4f); }
            for (int i = 1; i <= seg; i++) p.I.AddRange(new[] { c, c + i, c + i + 1 });
        }
    }

    public Node3D Build(Dictionary<string, ShaderMaterial> mats, bool mirror)
    {
        var root = new Node3D { Position = _origin };
        foreach (var (name, p) in _parts)
        {
            if (p.V.Count == 0) continue;
            var arr = new Godot.Collections.Array(); arr.Resize((int)Mesh.ArrayType.Max);
            arr[(int)Mesh.ArrayType.Vertex] = p.V.ToArray(); arr[(int)Mesh.ArrayType.Normal] = p.N.ToArray();
            arr[(int)Mesh.ArrayType.TexUV] = p.U.ToArray(); arr[(int)Mesh.ArrayType.Color] = p.C.ToArray(); arr[(int)Mesh.ArrayType.Index] = p.I.ToArray();
            var mesh = new ArrayMesh(); mesh.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, arr); mesh.SurfaceSetMaterial(0, mats[name]);
            root.AddChild(new MeshInstance3D { Mesh = mesh, Name = name });
        }
        if (mirror) root.Scale = new Vector3(1, -1, 1);
        if (mirror) root.Position = new Vector3(_origin.X, -_origin.Y, _origin.Z);
        return root;
    }
}
