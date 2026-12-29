using Godot;

namespace TvPlatformer;

/// <summary>Adds the game's own input actions (prefix tv_) in code, so no project settings are needed.</summary>
public static class TvInput
{
    public const string Left = "tv_left", Right = "tv_right", Forward = "tv_forward", Back = "tv_back", Jump = "tv_jump", Chime = "tv_chime",
        CamLeft = "tv_cam_left", CamRight = "tv_cam_right", CamUp = "tv_cam_up", CamDown = "tv_cam_down",
        Up = "tv_menu_up", Down = "tv_menu_down", Ok = "tv_menu_ok", Pause = "tv_pause", Exit = "tv_exit";
    public static readonly string[] All = { Left, Right, Forward, Back, Jump, Chime, CamLeft, CamRight, CamUp, CamDown, Up, Down, Ok, Pause, Exit };

    public static void Register()
    {
        if (InputMap.HasAction(Left)) return;
        Add(Left, K(Key.A), K(Key.Left), A(JoyAxis.LeftX, -1));
        Add(Right, K(Key.D), K(Key.Right), A(JoyAxis.LeftX, 1));
        Add(Forward, K(Key.W), K(Key.Up), A(JoyAxis.LeftY, -1));
        Add(Back, K(Key.S), K(Key.Down), A(JoyAxis.LeftY, 1));
        Add(Jump, K(Key.Space), B(JoyButton.A));
        Add(Chime, K(Key.E), K(Key.Shift), M(MouseButton.Left), B(JoyButton.X), B(JoyButton.B));
        Add(CamLeft, A(JoyAxis.RightX, -1));
        Add(CamRight, A(JoyAxis.RightX, 1));
        Add(CamUp, A(JoyAxis.RightY, -1));
        Add(CamDown, A(JoyAxis.RightY, 1));
        Add(Up, K(Key.W), K(Key.Up), A(JoyAxis.LeftY, -1), B(JoyButton.DpadUp));
        Add(Down, K(Key.S), K(Key.Down), A(JoyAxis.LeftY, 1), B(JoyButton.DpadDown));
        Add(Ok, K(Key.Space), K(Key.Enter), K(Key.E), M(MouseButton.Left), B(JoyButton.A));
        Add(Pause, K(Key.P), K(Key.Tab), B(JoyButton.Start));
        Add(Exit, K(Key.Escape), B(JoyButton.Back));
    }

    static void Add(string name, params InputEvent[] events)
    {
        InputMap.AddAction(name, 0.25f);
        foreach (var e in events) { e.Device = -1; InputMap.ActionAddEvent(name, e); }
    }
    static InputEvent K(Key k) => new InputEventKey { PhysicalKeycode = k };
    static InputEvent A(JoyAxis a, float v) => new InputEventJoypadMotion { Axis = a, AxisValue = v };
    static InputEvent B(JoyButton b) => new InputEventJoypadButton { ButtonIndex = b };
    static InputEvent M(MouseButton b) => new InputEventMouseButton { ButtonIndex = b };
}

/// <summary>Sits in the main window and hands mouse movement to the game: a SubViewport does not get input events by itself.
/// It also keeps Esc from reaching the host while the game is being played (the host hears Exited instead).</summary>
public partial class InputTap : Node
{
    public PlatformerRoot Game;
    public override void _Input(InputEvent e)
    {
        if (Game == null || !IsInstanceValid(Game) || !Game.Active) return;
        if (e is InputEventMouseMotion mm) Game.OnMouse(mm.Relative);
        if (e is InputEventJoypadButton || e is InputEventJoypadMotion { AxisValue: > 0.4f or < -0.4f }) Game.UsingPad = true;
        else if (e is InputEventKey || e is InputEventMouseButton) Game.UsingPad = false;
        if (e.IsActionPressed(TvInput.Exit)) { GetViewport().SetInputAsHandled(); Game.Leave(); }
    }
}
