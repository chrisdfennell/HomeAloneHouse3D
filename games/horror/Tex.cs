using System;
using System.Collections.Generic;
using Godot;

namespace BasementHorror;

/// <summary>Every picture in the game, drawn by code: 64-pixel textures, a 5x7 pixel font and the lettered signs.</summary>
public static class Tex
{
    // Printable ASCII from space to ~, five columns a letter, lowest bit on top.
    const string Glyphs =
        "0000000000" + "00005F0000" + "0007000700" + "147F147F14" + "242A7F2A12" + "2313086462" + "3649552250" + "0005030000" +
        "001C224100" + "0041221C00" + "14083E0814" + "08083E0808" + "0050300000" + "0808080808" + "0060600000" + "2010080402" +
        "3E5149453E" + "00427F4000" + "4261514946" + "2141454B31" + "1814127F10" + "2745454539" + "3C4A494930" + "0171090503" +
        "3649494936" + "064949291E" + "0036360000" + "0056360000" + "0814224100" + "1414141414" + "0041221408" + "0201510906" +
        "324979413E" + "7E1111117E" + "7F49494936" + "3E41414122" + "7F4141221C" + "7F49494941" + "7F09090901" + "3E4149497A" +
        "7F0808087F" + "00417F4100" + "2040413F01" + "7F08142241" + "7F40404040" + "7F020C027F" + "7F0408107F" + "3E4141413E" +
        "7F09090906" + "3E4151215E" + "7F09192946" + "4649494931" + "01017F0101" + "3F4040403F" + "1F2040201F" + "3F4038403F" +
        "6314081463" + "0708700807" + "6151494543" + "007F414100" + "0204081020" + "0041417F00" + "0402010204" + "4040404040" +
        "0001020400" + "2054545478" + "7F48444438" + "3844444420" + "384444487F" + "3854545418" + "087E090102" + "0C5252523E" +
        "7F08040478" + "00447D4000" + "2040443D00" + "7F10284400" + "00417F4000" + "7C04180478" + "7C08040478" + "3844444438" +
        "7C14141408" + "081414187C" + "7C08040408" + "4854545420" + "043F444020" + "3C4040207C" + "1C2040201C" + "3C4030403C" +
        "4428102844" + "0C5050503C" + "4464544C44" + "0008364100" + "00007F0000" + "0041360800" + "0804081008";

    static ImageTexture _font;

    static bool Dot(char ch, int x, int y)
    {
        if (ch < ' ' || ch > '~') ch = '?';
        int i = (ch - ' ') * 10 + x * 2;
        return (Convert.ToInt32(Glyphs.Substring(i, 2), 16) >> y & 1) == 1;
    }

    public static ImageTexture Font()
    {
        if (_font != null) return _font;
        var img = Image.CreateEmpty(95 * 6, 8, false, Image.Format.Rgba8);
        for (int c = 0; c < 95; c++)
            for (int x = 0; x < 5; x++)
                for (int y = 0; y < 7; y++)
                    if (Dot((char)(32 + c), x, y)) img.SetPixel(c * 6 + x, y, Colors.White);
        return _font = ImageTexture.CreateFromImage(img);
    }

    public static void Write(Image img, string s, int x, int y, Color c, int size = 1)
    {
        foreach (char ch in s)
        {
            for (int i = 0; i < 5; i++)
                for (int j = 0; j < 7; j++)
                    if (Dot(ch, i, j)) img.FillRect(new Rect2I(x + i * size, y + j * size, size, size), c);
            x += 6 * size;
        }
    }

    public static ImageTexture Sign(string[] lines, int w, int h, Color back, Color ink, int size = 1, bool frame = true)
    {
        var img = Image.CreateEmpty(w, h, false, Image.Format.Rgba8);
        img.Fill(back);
        if (frame) { img.FillRect(new Rect2I(1, 1, w - 2, h - 2), ink); img.FillRect(new Rect2I(2, 2, w - 4, h - 4), back); }
        int y = (h - lines.Length * 9 * size + 2 * size) / 2;
        foreach (string l in lines) { Write(img, l, (w - l.Length * 6 * size + size) / 2, y, ink, size); y += 9 * size; }
        return ImageTexture.CreateFromImage(img);
    }

    static ImageTexture Make(Func<int, int, Random, Color> f, int seed, int w = 64, int h = 64)
    {
        var r = new Random(seed);
        var img = Image.CreateEmpty(w, h, false, Image.Format.Rgba8);
        for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) img.SetPixel(x, y, f(x, y, r));
        return ImageTexture.CreateFromImage(img);
    }

    static float Hash(int x, int y, int s)
    {
        unchecked { uint h = (uint)(x * 374761393 + y * 668265263 + s * 1442695041); h = (h ^ (h >> 13)) * 1274126177; return ((h ^ (h >> 16)) & 0xffff) / 65535f; }
    }

    /// Smooth noise that repeats every 64 pixels.
    static float N(int x, int y, int cell, int s)
    {
        int m = 64 / cell, a = x / cell, b = y / cell; float u = x % cell / (float)cell, v = y % cell / (float)cell;
        float P(int i, int j) => Hash((i % m + m) % m, (j % m + m) % m, s);
        return Mathf.Lerp(Mathf.Lerp(P(a, b), P(a + 1, b), u), Mathf.Lerp(P(a, b + 1), P(a + 1, b + 1), u), v);
    }

    static Color C(float r, float g, float b, float k) => new(Mathf.Clamp(r * k, 0, 1), Mathf.Clamp(g * k, 0, 1), Mathf.Clamp(b * k, 0, 1));

    public static Dictionary<string, Texture2D> All()
    {
        var d = new Dictionary<string, Texture2D>();
        d["brick"] = Make((x, y, r) =>
        {
            int row = y / 8, bx = (x + row % 2 * 8) % 64; bool gap = y % 8 == 7 || bx % 16 == 15;
            float k = 0.72f + 0.35f * Hash(bx / 16, row, 3) + 0.12f * Hash(x, y, 1) - 0.3f * N(x, y, 16, 9);
            return gap ? C(.20f, .19f, .18f, 1) : C(.52f, .36f, .27f, k);
        }, 1);
        d["tile"] = Make((x, y, r) =>
        {
            bool gap = y % 16 == 15 || x % 16 == 15; float worn = N(x, y, 16, 4) * .5f + N(x, y, 8, 5) * .5f;
            float k = .85f + .15f * Hash(x / 16, y / 16, 8) + (x % 16 == 1 || y % 16 == 1 ? .14f : 0) - (worn > .66f ? .38f : 0) + .05f * Hash(x, y, 2);
            return gap ? C(.22f, .25f, .23f, 1) : C(.55f, .70f, .62f, k);
        }, 2);
        d["plaster"] = Make((x, y, r) =>
        {
            float k = .75f + .25f * N(x, y, 16, 6) + .12f * Hash(x, y, 7); bool crack = Math.Abs(N(x, y, 16, 12) - .5f) < .012f && N(x, y, 32, 13) > .62f;
            return C(.62f, .58f, .48f, crack ? .5f : k);
        }, 3);
        d["conc"] = Make((x, y, r) =>
        {
            bool gap = x % 32 == 31 || y % 32 == 31; float k = .8f + .3f * N(x, y, 8, 15) + .16f * Hash(x, y, 16);
            return C(.47f, .48f, .45f, gap ? .55f : k);
        }, 4);
        d["low"] = Make((x, y, r) =>
        {
            bool gap = x % 16 == 15 || y % 16 == 15; float k = .55f + .4f * N(x, y, 16, 25) + .12f * Hash(x, y, 26);
            return C(.36f, .42f, .40f, gap ? .5f : k);
        }, 5);
        d["ceil"] = Make((x, y, r) =>
        {
            bool gap = y % 21 == 20; float k = .55f + .3f * N(x, y, 16, 35) + .1f * Hash(x, y, 36);
            return C(.42f, .42f, .40f, gap ? .5f : k);
        }, 6);
        d["edge"] = Make((x, y, r) =>
        {
            float worn = N(x, y, 8, 45) * .6f + Hash(x, y, 46) * .4f; bool stripe = (x + y) / 8 % 2 == 0;
            return worn > .72f ? C(.40f, .40f, .36f, .9f) : stripe ? C(.93f, .70f, .20f, .9f) : C(.17f, .16f, .14f, 1);
        }, 7);
        d["metal"] = Make((x, y, r) =>
        {
            bool rivet = x % 16 is 3 or 4 && y % 16 is 3 or 4 && x % 16 < 5; float k = .75f + .15f * N(x, y, 16, 55) + .08f * Hash(x, y / 4, 56);
            if (y % 32 == 31 || x % 32 == 31) k *= .5f;
            float rust = N(x, y, 8, 57);
            return rust > .74f ? C(.50f, .28f, .15f, k) : C(.36f, .45f, .45f, rivet ? k * 1.35f : k);
        }, 8);
        d["rust"] = Make((x, y, r) =>
        {
            float a = N(x, y, 8, 65) * .6f + N(x, y, 4, 66) * .4f; float k = .7f + .3f * Hash(x, y, 67);
            return a > .5f ? C(.52f, .29f, .15f, k) : C(.30f, .33f, .31f, k);
        }, 9);
        d["wood"] = Make((x, y, r) =>
        {
            bool gap = y % 16 == 15; float k = .75f + .25f * Hash(x / 9, y, 75) + .15f * N(x, y, 16, 76);
            return C(.50f, .34f, .19f, gap ? .45f : k);
        }, 10);
        d["paint"] = Make((x, y, r) => C(.75f, .75f, .72f, .85f + .15f * Hash(x, y, 85) - (N(x, y, 8, 86) > .78f ? .35f : 0)), 11);
        d["skin"] = Make((x, y, r) =>
        {   // the oilskin he wears: long wet folds
            float fold = .5f + .5f * Mathf.Sin(x / 64f * Mathf.Tau * 5 + N(x, y, 16, 95) * 3); float k = .45f + .55f * fold + .1f * Hash(x, y, 96);
            return C(.50f, .50f, .34f, k);
        }, 12);
        d["door"] = Make((x, y, r) =>
        {
            float k = .8f + .15f * N(x, y, 16, 105) + .08f * Hash(x, y, 106); bool rib = x % 32 < 3 || y % 21 < 2;
            if (y > 50 && (x + y) / 6 % 2 == 0) return C(.80f, .58f, .18f, k * .9f);
            return C(.42f, .20f, .15f, rib ? k * 1.4f : k);
        }, 13);
        // His face: the board that measures how deep the water is.
        var face = Image.CreateEmpty(24, 48, false, Image.Format.Rgba8);
        var ink = new Color(.07f, .07f, .06f);
        face.Fill(new Color(.93f, .93f, .82f));
        for (int i = 0; i < 12; i++) face.FillRect(new Rect2I(0, i * 4 + 1, i % 3 == 0 ? 11 : 6, 2), ink);
        for (int i = 0; i < 4; i++) Write(face, (4 - i).ToString(), 15, i * 12 + 2, ink);
        d["face"] = ImageTexture.CreateFromImage(face);
        return d;
    }
}
