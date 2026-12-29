using Godot;
using System.Collections.Generic;

namespace ChristmasHouse;

/// <summary>The material library: blender/materials.py names the slots, textures/ holds their pictures.</summary>
public static class Look
{
    static Godot.Collections.Dictionary _info;
    static readonly Dictionary<string, Material> _made = new();

    static float F(Godot.Collections.Dictionary d, string k, float or) => d.TryGetValue(k, out var v) ? v.AsSingle() : or;
    static Texture2D T(Godot.Collections.Dictionary d, string k) => d.TryGetValue(k, out var v) ? GD.Load<Texture2D>("res://textures/" + v.AsString()) : null;

    public static Material Get(string name)
    {
        if (_made.TryGetValue(name, out var m)) return m;
        _info ??= Json.ParseString(FileAccess.GetFileAsString("res://data/materials.json")).AsGodotDictionary();
        if (!_info.TryGetValue(name, out var v)) { GD.PushWarning($"no material called '{name}'"); return _made[name] = null; }
        return _made[name] = Make(name, v.AsGodotDictionary());
    }

    /// <summary>Bark and needles with snow on what faces up.</summary>
    public static ShaderMaterial Snowy(string name, Color color, Texture2D c, Texture2D n, Texture2D arm, Vector3 scale, Vector3 offset, float cut)
    {
        var s = new ShaderMaterial { ResourceName = name, Shader = GD.Load<Shader>(cut > 0 ? "res://shaders/snowy_needles.gdshader" : "res://shaders/snowy.gdshader") };
        s.SetShaderParameter("color_map", c);
        s.SetShaderParameter("normal_map", n);
        s.SetShaderParameter("arm_map", arm);
        s.SetShaderParameter("color", color);
        s.SetShaderParameter("uv_scale", scale);
        s.SetShaderParameter("uv_offset", offset);
        s.SetShaderParameter("cut", cut);
        if (cut > 0) { s.SetShaderParameter("from", .25f); s.SetShaderParameter("snow", .85f); }
        return s;
    }

    static Material Make(string name, Godot.Collections.Dictionary d)
    {
        var colour = new Color(d["color"].AsString());
        Texture2D c = T(d, "c"), n = T(d, "n"), arm = T(d, "arm");
        if (d.TryGetValue("shader", out var sh) && sh.AsString() == "shade")
        {
            var s = new ShaderMaterial { ResourceName = name, Shader = GD.Load<Shader>("res://shaders/shade.gdshader") };
            s.SetShaderParameter("cloth", c ?? GD.Load<Texture2D>("res://textures/fab_cream_c.jpg"));
            s.SetShaderParameter("cloth_n", n);
            s.SetShaderParameter("color", colour);
            return s;
        }
        if (sh.VariantType == Variant.Type.String && sh.AsString() == "snowy") return Snowy(name, colour, c, n, arm, Vector3.One, Vector3.Zero, 0);
        var b = new StandardMaterial3D
        {
            ResourceName = name, AlbedoColor = colour, AlbedoTexture = c, Roughness = Mathf.Min(1, F(d, "rough", 1)), Metallic = F(d, "metal", 0), MetallicSpecular = .5f,
            TextureFilter = BaseMaterial3D.TextureFilterEnum.LinearWithMipmapsAnisotropic,
        };
        if (d.TryGetValue("shader", out var leaf) && leaf.AsString() == "leaf") { b.CullMode = BaseMaterial3D.CullModeEnum.Disabled; b.BacklightEnabled = true; b.Backlight = new Color(.05f, .09f, .03f); }
        if (d.TryGetValue("tall", out var tall)) { b.Uv1Scale = new Vector3(1, tall.AsSingle(), 1); b.Uv1Offset = new Vector3(0, 1 - tall.AsSingle(), 0); }
        if (n != null && F(d, "bump", 1) > 0) { b.NormalEnabled = true; b.NormalTexture = n; b.NormalScale = F(d, "bump", 1); }
        if (arm != null)
        {
            b.AOEnabled = true; b.AOTexture = arm; b.AOTextureChannel = BaseMaterial3D.TextureChannel.Red;
            b.RoughnessTexture = arm; b.RoughnessTextureChannel = BaseMaterial3D.TextureChannel.Green;
        }
        float coat = F(d, "coat", 0), alpha = F(d, "alpha", 1);
        if (coat > 0) { b.ClearcoatEnabled = true; b.Clearcoat = coat; b.ClearcoatRoughness = .28f; }
        if (alpha < 1) { b.Transparency = BaseMaterial3D.TransparencyEnum.Alpha; b.AlbedoColor = new Color(colour, alpha); }
        if (d.TryGetValue("emit", out var e) && e.VariantType == Variant.Type.String)
        {
            b.EmissionEnabled = true;
            b.Emission = new Color(e.AsString());
            b.EmissionEnergyMultiplier = F(d, "power", 1) * 2;
        }
        return b;
    }
}
