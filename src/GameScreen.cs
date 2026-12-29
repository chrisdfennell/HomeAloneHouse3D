using Godot;
using System.Linq;

namespace ChristmasHouse;

/// <summary>A game that lives in a screen in the house. The game is any scene whose root has the signals Exited and Finished, a bool Active and the methods Begin and Halt.
/// The games read keys and mouse from the engine themselves; the house keeps the mouse captured the whole time, so they never touch it.</summary>
public partial class GameScreen : Node
{
    public string Title, ScenePath, OnSound, OffSound;
    public MeshInstance3D Screen;
    public Vector3 Seat;                 // where your eyes are when you sit in front of it
    public Vector3 StandAt;
    public float Wear;                   // 0 clean television .. 1 tired monitor
    public Color Tint = Colors.White;
    public bool Playing, Done;
    public SubViewport View;
    public Node Game;
    ShaderMaterial _mat;
    TextureRect _full;
    CanvasLayer _layer;
    float _power;
    SubViewport[] _inner;                // pictures the game itself draws into

    void Draw(SubViewport.UpdateMode m)
    {
        if (View.RenderTargetUpdateMode == m) return;
        View.RenderTargetUpdateMode = m;
        foreach (var v in _inner) v.RenderTargetUpdateMode = m;
    }

    public override void _Ready()
    {
        View = new SubViewport { Name = "View", Size = new Vector2I(1280, 720), OwnWorld3D = true, AudioListenerEnable3D = true, RenderTargetUpdateMode = SubViewport.UpdateMode.Disabled, HandleInputLocally = false, Msaa3D = Viewport.Msaa.Msaa2X };
        AddChild(View);
        Game = GD.Load<PackedScene>(ScenePath).Instantiate();
        if (Game is TvPlatformer.PlatformerRoot tv) { tv.GrabMouse = false; tv.Remember = !Main.I.Testing; }
        BasementHorror.HorrorRoot.CaptureMouse = false;
        View.AddChild(Game);
        _inner = Game.FindChildren("*", "SubViewport", true, false).Cast<SubViewport>().ToArray();
        Game.Connect("Exited", Callable.From(() => { if (Playing) Main.I.LeaveScreen(); }));
        Game.Connect("Finished", Callable.From(() => { if (!Done) { Done = true; Main.I.GameFinished(this); } }));
        var a = Screen.GetAabb();
        _mat = new ShaderMaterial { Shader = GD.Load<Shader>("res://shaders/screen3d.gdshader") };
        _mat.SetShaderParameter("tex", View.GetTexture());
        _mat.SetShaderParameter("aspect", 16f / 9f / (a.Size.X / a.Size.Y));
        _mat.SetShaderParameter("tint", Tint);
        _mat.SetShaderParameter("lines", 150f + 90 * Wear);
        _mat.SetShaderParameter("bright", 1.4f);
        _mat.SetShaderParameter("dust", GD.Load<Texture2D>("res://textures/metal_arm.jpg"));
        Screen.MaterialOverride = _mat;
        _layer = new CanvasLayer { Layer = 5, Visible = false };
        AddChild(_layer);
        var black = new ColorRect { Color = Colors.Black };
        black.SetAnchorsPreset(Control.LayoutPreset.FullRect);
        _layer.AddChild(black);
        var tube = new ShaderMaterial { Shader = GD.Load<Shader>("res://shaders/tube.gdshader") };
        tube.SetShaderParameter("amount", Wear);
        tube.SetShaderParameter("tint", Tint);
        _full = new TextureRect { Texture = View.GetTexture(), ExpandMode = TextureRect.ExpandModeEnum.IgnoreSize, StretchMode = TextureRect.StretchModeEnum.KeepAspectCentered, Material = tube, MouseFilter = Control.MouseFilterEnum.Ignore };
        _full.SetAnchorsPreset(Control.LayoutPreset.FullRect);
        _layer.AddChild(_full);
    }

    public Vector3 Centre => Screen.GlobalTransform * Screen.GetAabb().GetCenter();

    /// <summary>The spot where the picture just fills the view.</summary>
    public Transform3D Close(float fov)
    {
        var a = Screen.GetAabb();
        var s = GetViewport().GetVisibleRect().Size;
        float w = a.Size.X, h = Mathf.Min(a.Size.Y, w * 9 / 16);
        float t = Mathf.Tan(Mathf.DegToRad(fov / 2));
        float dist = Mathf.Max(h / 2 / t, w / 2 / (t * s.X / s.Y));
        var n = Screen.GlobalBasis.Z.Normalized();
        return new Transform3D(Basis.LookingAt(-n), Centre + n * dist);
    }

    public void Start()
    {
        Playing = true;
        _layer.Visible = true;
        Draw(SubViewport.UpdateMode.Always);
        Game.ProcessMode = ProcessModeEnum.Inherit;
        Loud(1);
        Game.Call("Begin");
    }

    public void Stop()
    {
        Playing = false;
        _layer.Visible = false;
        Game.Call("Halt");
    }

    /// <summary>The attract music of the television is heard near it only.</summary>
    void Loud(float v) { if (Game is TvPlatformer.PlatformerRoot tv && !Mathf.IsEqualApprox(tv.Volume, v)) tv.Volume = v; }

    public override void _Input(InputEvent e)
    {
        if (!Playing) return;
        GetViewport().SetInputAsHandled();
        if (e is InputEventKey { PhysicalKeycode: Key.Escape, Pressed: true } or InputEventJoypadButton { ButtonIndex: JoyButton.Back, Pressed: true }) { Main.I.LeaveScreen(); return; }
        if (e is InputEventMouseButton { Pressed: true } && !Main.I.Testing) Input.MouseMode = Input.MouseModeEnum.Captured;      // after switching to another program and back
    }

    public override void _Process(double delta)
    {
        if (Playing) return;
        var p = Main.I.Player.Cam.GlobalPosition;
        bool near = p.DistanceTo(Centre) < 8.5f && (p - Centre).Dot(Screen.GlobalBasis.Z) > -.2f && Mathf.Abs(p.Y - Centre.Y) < 2.2f;
        Draw(near ? SubViewport.UpdateMode.Always : SubViewport.UpdateMode.Disabled);
        Loud(Mathf.Clamp(1.15f - p.DistanceTo(Centre) / 6, 0, 1));
        Game.ProcessMode = near ? ProcessModeEnum.Inherit : ProcessModeEnum.Disabled;
        _power = Mathf.MoveToward(_power, near ? 1 : 0, (float)delta * 1.5f);
        _mat.SetShaderParameter("power", _power);
    }
}
