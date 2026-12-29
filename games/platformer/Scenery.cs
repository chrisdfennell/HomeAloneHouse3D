using System.Collections.Generic;
using Godot;

namespace TvPlatformer;

/// <summary>Light, air and falling snow for a scene.</summary>
public static class Air
{
    public static void Make(Node3D into, Color top, Color mid, Color low, float stars, Color ambient, float ambientE, Color sun, float sunE, Vector3 sunTurn, Color fog, float fogFrom, float fogTo, float fogMax = 1)
    {
        var sky = Geo.Mat("backdrop"); sky.SetShaderParameter("top", top); sky.SetShaderParameter("mid", mid); sky.SetShaderParameter("low", low); sky.SetShaderParameter("stars", stars);
        var env = new Environment
        {
            BackgroundMode = Environment.BGMode.Sky, Sky = new Sky { SkyMaterial = sky, RadianceSize = Sky.RadianceSizeEnum.Size64 },
            AmbientLightSource = Environment.AmbientSource.Color, AmbientLightColor = ambient, AmbientLightEnergy = ambientE, ReflectedLightSource = Environment.ReflectionSource.Sky,
            TonemapMode = Environment.ToneMapper.Filmic, TonemapWhite = 3.2f, TonemapExposure = 1.05f,
            FogEnabled = true, FogMode = Environment.FogModeEnum.Depth, FogLightColor = fog, FogLightEnergy = 1, FogDepthBegin = fogFrom, FogDepthEnd = fogTo, FogDepthCurve = 1.3f, FogDensity = fogMax, FogSkyAffect = 0,
            GlowEnabled = true, GlowIntensity = 0.55f, GlowBloom = 0.02f, GlowHdrThreshold = 1.1f, GlowBlendMode = Environment.GlowBlendModeEnum.Additive
        };
        into.AddChild(new WorldEnvironment { Environment = env });
        into.AddChild(new DirectionalLight3D
        {
            LightColor = sun, LightEnergy = sunE, RotationDegrees = sunTurn, ShadowEnabled = true, ShadowBlur = 1.6f, ShadowOpacity = 0.8f,
            DirectionalShadowMode = DirectionalLight3D.ShadowMode.Parallel2Splits, DirectionalShadowMaxDistance = 55, SkyMode = DirectionalLight3D.SkyModeEnum.LightOnly
        });
    }

    public static CpuParticles3D Snow(int n, Vector3 box) => new()
    {
        Amount = n, Lifetime = 7, Preprocess = 7, LocalCoords = false, EmissionShape = CpuParticles3D.EmissionShapeEnum.Box, EmissionBoxExtents = box, Direction = Vector3.Down, Spread = 25,
        InitialVelocityMin = 1.2f, InitialVelocityMax = 2.4f, Gravity = Vector3.Zero, ScaleAmountMin = 0.5f, ScaleAmountMax = 1.3f, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        Mesh = new QuadMesh { Size = Vector2.One * 0.1f, Material = new StandardMaterial3D { ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded, AlbedoColor = new(0.93f, 0.96f, 1, 0.85f), Transparency = BaseMaterial3D.TransparencyEnum.Alpha, BillboardMode = BaseMaterial3D.BillboardModeEnum.Particles, DistanceFadeMode = BaseMaterial3D.DistanceFadeModeEnum.PixelAlpha, DistanceFadeMinDistance = 2, DistanceFadeMaxDistance = 7,
            AlbedoTexture = new GradientTexture2D { Width = 32, Height = 32, Fill = GradientTexture2D.FillEnum.Radial, FillFrom = new(0.5f, 0.5f), FillTo = new(1, 0.5f), Gradient = new Gradient { Offsets = new[] { 0.55f, 0.95f }, Colors = new[] { Colors.White, new Color(1, 1, 1, 0) } } } } }
    };
}

public sealed partial class Level
{
    Node3D[] hands; readonly List<Node3D> wheels = new();

    bool Clear(Vector3 p, float r)
    {
        foreach (var s in Route) { var d = p - s.C; d.Y = 0; if (d.Length() < r + Mathf.Max(s.HalfLen, s.Radius) + 6) return false; if (s.Body is Mover m && new Vector2(p.X - s.C.X - m.Way.X, p.Z - s.C.Z - m.Way.Z).Length() < r + 8) return false; }
        foreach (var e in extra) if (new Vector2(p.X - e.X, p.Z - e.Z).Length() < r + 6) return false;
        return true;
    }

    /// <summary>Places things beside the way, never on it.</summary>
    void Scatter(int n, float near, float far, float r, System.Action<Vector3, int> put)
    {
        var used = new List<Vector3>();
        for (int i = 0, tries = 0; i < n && tries < n * 30; tries++)
        {
            var s = Route[rng.RandiRange(0, Route.Count - 1)]; float a = rng.RandfRange(0, Mathf.Tau), d = rng.RandfRange(near, far);
            var p = s.C + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * d;
            if (!Clear(p, r) || used.Exists(u => u.DistanceTo(p) < r * 2.1f)) continue;
            used.Add(p); g.At(Vector3.Zero); put(p, i); i++; if (g.Count > 60000) Flush();
        }
        g.At(Vector3.Zero);
    }

    void Surround()
    {
        var mid = Vector3.Zero; foreach (var s in Route) mid += s.C; mid /= Route.Count;
        if (Id == 1)
        {
            Air.Make(this, new("101a3d"), new("2f4380"), new("8fa3cf"), 0.9f, new("8ea4d8"), 0.62f, new("ffe2b8"), 1.25f, new(-42, 38, 0), new("7288bd"), 26, 125, 0.95f);
            AddChild(snow = Air.Snow(260, new(18, 5, 18)));
            float sea = -13;
            // soft snow far below, in dunes
            Plain(mid, sea, Pal.Ice.Lerp(Pal.Night, 0.5f), 0);
            Scatter(26, 9, 30, 4, (p, i) =>
            {
                float y = p.Y - rng.RandfRange(1.5f, 6); p.Y = y; float r = rng.RandfRange(3, 4.4f);
                Color deep = Pal.Slate.Lerp(Pal.Night, 0.5f);
                g.Lathe(p, 20, k => k < 3 ? deep.Lerp(Pal.Ice, k * 0.28f) : Pal.Snow, r * 2.6f, -18, r * 1.9f, -9, r * 1.5f, -5, r * 1.22f, -2.4f, r * 1.08f, -1, r * 0.8f, -0.2f, 0, 0.1f);
                Solid(new CylinderShape3D { Radius = r, Height = 12 }, p + Vector3.Down * 6.4f, 0);
                if (i % 2 == 0) g.House(new(new Basis(Vector3.Up, Mathf.Round(rng.RandfRange(0, 7)) * 0.8f), p + new Vector3(-0.7f, -0.1f, 0)), new Vector3(2.2f, 2.1f, 2.4f) * rng.RandfRange(0.8f, 1.05f), i % 4 == 0 ? Pal.Cream : Pal.Wood, i % 3 == 0 ? Pal.Pine : Pal.Night, true);
                g.Fir(p + new Vector3(r * 0.5f, -0.2f, 0.6f), rng.RandfRange(2.8f, 5), i); g.Fir(p + new Vector3(r * -0.2f, -0.3f, -r * 0.6f), rng.RandfRange(2.2f, 4), i + 1);
            });
            Scatter(14, 16, 44, 3, (p, i) => g.Fir(new(p.X, sea - 1, p.Z), rng.RandfRange(14, 24), i));
            Color[] b = { Pal.Berry, Pal.Brass, Pal.Pine, Pal.Ice };
            Scatter(16, 12, 34, 2.4f, (p, i) => g.Bauble(p + Vector3.Up * rng.RandfRange(6, 15), rng.RandfRange(1.2f, 2.3f), b[i % 4]));
        }
        else if (Id == 2)
        {
            Air.Make(this, new("0d1a2e"), new("16324a"), new("26506a"), 0, new("7fa0bd"), 0.55f, new("ffd3a0"), 1.3f, new(-48, -35, 0), new("1c3d55"), 24, 110, 1);
            Cloth(mid, -15);
            Scatter(18, 10, 30, 3, (p, i) =>
            {
                p.Y = -15; float r = rng.RandfRange(2, 3), h = rng.RandfRange(13, 22);
                if (i % 3 == 0) Mug(p, r * 1.2f, h * 0.7f, i);
                else if (i % 3 == 1) Jar(p, r, h, i);
                else for (int k = 0; k < 6; k++) { g.T = new(new Basis(Vector3.Up, rng.RandfRange(-0.4f, 0.4f)), p + Vector3.Up * k * 2.4f); Tin(Vector3.Zero, r * (1 - k * 0.05f), 2.4f, i + k); }
                g.T = Transform3D.Identity; Solid(new CylinderShape3D { Radius = r * 1.25f, Height = h }, p + Vector3.Up * h / 2, 0);
            });
            // spoons and whisks hanging from the dark, lamps between them
            Scatter(12, 9, 26, 1.5f, (p, i) =>
            {
                p.Y += rng.RandfRange(7, 11); g.Mt(0.7f).Rod(p, p + Vector3.Up * 9, 0.16f, Pal.Slate, 8);
                if (i % 2 == 0) g.Ball(p + Vector3.Down * 0.9f, new(0.8f, 1.2f, 0.25f), Pal.Slate, 16);
                else for (int k = 0; k < 4; k++) { g.At(new(new Basis(Vector3.Up, k * Mathf.Pi / 4), p + Vector3.Down * 1.4f)); g.Arc(Vector3.Zero, 0.9f, 0.05f, 0, Mathf.Tau, Pal.Slate, 18, 5); }
                g.At(Vector3.Zero).Mt();
            });
            Scatter(9, 12, 30, 2.5f, (p, i) =>
            {
                p.Y += rng.RandfRange(7, 12); g.Lathe(p, Pal.Pine, 24, 1.9f, 0, 1.6f, 0.5f, 0.5f, 1.3f, 0.2f, 1.9f, 0, 1.9f).Mt(0, 1.2f).Ball(p, Vector3.One * 0.75f, Pal.Flame, 14).Mt().Rod(p + Vector3.Up * 1.8f, p + Vector3.Up * 40, 0.06f, Pal.Cream, 6);
                AddChild(new MeshInstance3D { Mesh = Candle.Halo, Position = p, Scale = Vector3.One * 8, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off });
            });
        }
        else
        {
            Air.Make(this, new("0b1230"), new("1a2756"), new("2b3a72"), 0.8f, new("8c97c9"), 0.55f, new("ffd9a6"), 1.35f, new(-55, 25, 0), new("1c274f"), 26, 95, 0.95f);
            var m = TowerMid; float top = End.GlobalPosition.Y;
            // the inside of the tower: tall panels with slit windows, and room between them for the night
            for (int i = 0; i < 24; i++)
            {
                float a = i * Mathf.Tau / 24; var d = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)); g.At(new(new Basis(Vector3.Up, a), m + d * 47));
                g.Box(new(0, (top - 8) / 2, 0), new(10.5f, top + 12, 1.6f), i % 2 == 0 ? Pal.Ink.Lerp(Pal.Night, 0.7f) : Pal.Night, 0.2f).Box(new(5.9f, (top - 8) / 2, -0.6f), new(1.1f, top + 14, 1.6f), Pal.WoodDark, 0.15f);
                for (int k = 0; k < 4; k++) { float y = 3 + k * 11 + (i % 2) * 4; if (y > top - 4) continue; g.Mt(0, 0.8f).Box(new(0, y, -0.8f), new(2, 4.4f, 0.2f), Pal.Flame, 0.1f).Mt().Box(new(0, y, -0.95f), new(0.2f, 4.6f, 0.2f), Pal.WoodDark, 0.02f).Box(new(0, y - 2.4f, -1.1f), new(2.8f, 0.35f, 0.7f), Pal.Cream, 0.06f); }
            }
            g.At(Vector3.Zero); Flush();
            // the works in the middle: one shaft, many wheels
            g.Mt(0.8f).Drum(m + Vector3.Down * 30, 1.1f, 34 + top, Pal.Brass, 20).Mt();
            for (int i = 0; i < 9; i++)
            {
                float r = 4.2f + (i * 5 % 4) * 1.1f; var w = new Geo().Mt(i % 2 == 0 ? 0.8f : 0).Cut(Vector3.Zero, Geo.Cog(r, (int)(r * 4), 0.6f), -0.45f, 0.45f, i % 2 == 0 ? Pal.Brass.Darkened(0.25f) : Pal.Wood, 0.12f).Drum(new(0, -0.6f, 0), r * 0.35f, 1.2f, Pal.WoodDark, 18, 0.1f).Mt().Node();
                w.Position = m + new Vector3(0, -6 + i * (top + 6) / 9f, 0); AddChild(w); wheels.Add(w);
            }
            // a clock face looks in from the far wall
            var face = new Node3D { Transform = new(new Basis(Vector3.Up, Mathf.Pi), m + new Vector3(0, top * 0.55f, 44)) }; AddChild(face); face.AddChild(Dial(9).Node(null, false));
            hands = new Node3D[] { new Geo().Box(new(0, 2, 0.75f), new(0.7f, 5, 0.2f), Pal.Ink, 0.1f).Node(), new Geo().Box(new(0, 3, 0.95f), new(0.45f, 7.4f, 0.2f), Pal.Berry, 0.1f).Node() };
            foreach (var h in hands) face.AddChild(h);
            Plain(m, -26, Pal.Ink, 0);
            AddChild(snow = Air.Snow(120, new(16, 5, 16)));
        }
    }

    public static Geo Dial(float r)
    {
        var d = new Geo().At(new(new Basis(Vector3.Right, Mathf.Pi / 2), Vector3.Zero)).Mt(0.8f).Drum(new(0, -0.5f, 0), r * 1.12f, 0.9f, Pal.Brass, 48, 0.2f).Mt(0, 0.55f).Drum(new(0, 0.3f, 0), r, 0.25f, Pal.Cream, 48, 0.05f).Mt().At(Vector3.Zero);
        for (int i = 0; i < 12; i++) { float a = i * Mathf.Tau / 12; d.At(new(new Basis(Vector3.Back, a), Vector3.Zero)); d.Box(new(0, r * 0.84f, 0.6f), new(i % 3 == 0 ? r * 0.09f : r * 0.045f, r * 0.2f, 0.12f), Pal.Ink, 0.02f); }
        return d.At(Vector3.Zero);
    }

    void Plain(Vector3 mid, float y, Color col, int seed)
    {
        var p = new Geo(); const int n = 44; const float s = 9;
        Vector3 P(int i, int j) { float x = (i - n / 2) * s, z = (j - n / 2) * s; return new(mid.X + x, y + 1.6f * Mathf.Sin(x * 0.06f + seed) + 1.4f * Mathf.Cos(z * 0.075f + x * 0.03f), mid.Z + z); }
        Vector3 N(int i, int j) => new Vector3(P(i - 1, j).Y - P(i + 1, j).Y, 2 * s, P(i, j - 1).Y - P(i, j + 1).Y).Normalized();
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) { p.Tri(P(i, j), P(i + 1, j), P(i + 1, j + 1), N(i, j), N(i + 1, j), N(i + 1, j + 1), col); p.Tri(P(i, j), P(i + 1, j + 1), P(i, j + 1), N(i, j), N(i + 1, j + 1), N(i, j + 1), col); }
        AddChild(p.Node(null, false));
    }
    void Cloth(Vector3 mid, float y)   // the kitchen table: a checked cloth
    {
        var p = new Geo(); const int n = 56; const float s = 5; mid = new(Mathf.Round(mid.X / s) * s, 0, Mathf.Round(mid.Z / s) * s);
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++)
            {
                var a = new Vector3(mid.X + (i - n / 2) * s, y, mid.Z + (j - n / 2) * s); int k = i % 2 + j % 2;
                p.Quad(a, a + new Vector3(s, 0, 0), a + new Vector3(s, 0, s), a + new Vector3(0, 0, s), Vector3.Up, k == 0 ? Pal.Cream : k == 1 ? Pal.Slate.Lerp(Pal.Cream, 0.35f) : Pal.Night);
            }
        AddChild(p.Node(null, false));
    }
    void Mug(Vector3 p, float r, float h, int i)
    {
        var col = i % 2 == 0 ? Pal.Berry.Lerp(Pal.Wood, 0.35f) : Pal.Night; g.Mt(0.15f).Lathe(p, col, 28, 0, 0, r * 0.92f, 0, r, 0.5f, r, h, r * 0.88f, h, r * 0.88f, h - 1.2f, 0, h - 1.2f).Mt();
        g.Drum(p + Vector3.Up * h * 0.4f, r + 0.05f, h * 0.2f, Pal.Cream, 28, 0.05f); g.Ball(p + new Vector3(0.3f, h - 0.9f, 0), new(r * 0.7f, 0.5f, r * 0.7f), Pal.Snow, 14);
        g.At(new(new Basis(Vector3.Up, i), p)).Mt(0.15f).Arc(new(r, h * 0.55f, 0), h * 0.24f, 0.45f, -Mathf.Pi / 2, Mathf.Pi / 2, col, 14, 8).Mt().At(Vector3.Zero);
    }
    void Jar(Vector3 p, float r, float h, int i)
    {
        g.Mt(0.3f).Drum(p, r, h * 0.8f, i % 2 == 0 ? Pal.Ice.Lerp(Pal.Slate, 0.5f) : Pal.Slate, 26, 0.5f).Mt().Drum(p + Vector3.Up * h * 0.8f, r * 0.82f, h * 0.1f, Pal.WoodDark, 24, 0.1f);
        g.Drum(p + Vector3.Up * h * 0.3f, r + 0.04f, h * 0.26f, Pal.Cream, 26, 0.04f).Drum(p + Vector3.Up * h * 0.33f, r + 0.07f, h * 0.03f, Pal.Berry, 26, 0.02f);
    }
}
