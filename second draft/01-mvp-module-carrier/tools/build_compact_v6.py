r"""Generate the compact 49 x 60 mm module-carrier board with KiCad's API.

Run this with KiCad's bundled Python, not the system Python:
    "C:\Users\C\AppData\Local\Programs\KiCad\10.0\bin\python.exe" tools\build_compact_v6.py build
    "C:\Users\C\AppData\Local\Programs\KiCad\10.0\bin\python.exe" tools\build_compact_v6.py zones
"""

import argparse
from pathlib import Path

import pcbnew


HERE = Path(__file__).resolve().parent.parent
SOURCE = HERE / "_4layer_stripped_for_compact_layout.kicad_pcb"
OUTPUT = HERE / "safira_mvp_module_carrier_double_side_compact_v6_49x60_4layer.kicad_pcb"


def mm(value: float) -> int:
    return pcbnew.FromMM(value)


def point(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(mm(x), mm(y))


def add_outline(board: pcbnew.BOARD) -> None:
    for start, end in [
        ((10, 10), (59, 10)),
        ((59, 10), (59, 70)),
        ((59, 70), (10, 70)),
        ((10, 70), (10, 10)),
    ]:
        edge = pcbnew.PCB_SHAPE(board)
        edge.SetShape(pcbnew.SHAPE_T_SEGMENT)
        edge.SetLayer(pcbnew.Edge_Cuts)
        edge.SetStart(point(*start))
        edge.SetEnd(point(*end))
        edge.SetWidth(mm(0.12))
        board.Add(edge)


def place(footprints, ref, x, y, angle=0, layer=None) -> None:
    footprint = footprints[ref]
    if layer is not None:
        footprint.SetLayer(layer)
    footprint.SetPosition(point(x, y))
    footprint.SetOrientationDegrees(angle)


def add_path(board, nets, layers, net_name, layer_name, width, points) -> None:
    for start, end in zip(points, points[1:]):
        track = pcbnew.PCB_TRACK(board)
        track.SetNet(nets[net_name])
        track.SetLayer(layers[layer_name])
        track.SetWidth(mm(width))
        track.SetStart(point(*start))
        track.SetEnd(point(*end))
        board.Add(track)


def add_via(board, nets, net_name, x, y) -> None:
    via = pcbnew.PCB_VIA(board)
    via.SetNet(nets[net_name])
    via.SetPosition(point(x, y))
    via.SetWidth(mm(0.8))
    via.SetDrill(mm(0.4))
    via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    board.Add(via)


def add_ground_zone(board, nets, layer) -> None:
    zone = pcbnew.ZONE(board)
    zone.SetLayer(layer)
    zone.SetNet(nets["GND"])
    zone.SetLocalClearance(mm(0.4))
    zone.SetMinThickness(mm(0.25))

    outline = zone.Outline()
    outline.NewOutline()
    for xy in [(10.5, 10.5), (58.5, 10.5), (58.5, 69.5), (10.5, 69.5)]:
        outline.Outline(0).Append(point(*xy))
    outline.Outline(0).SetClosed(True)
    board.Add(zone)


def move_footprint_artwork_to_fab(footprints) -> None:
    """Keep fabrication outlines, but avoid silkscreen collisions in this dense MVP."""
    for footprint in footprints.values():
        footprint.GetField(1).SetVisible(False)
        footprint.GetField(2).SetVisible(False)
        for item in footprint.GraphicalItems():
            if item.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                item.SetLayer(pcbnew.F_Fab)


def add_silkscreen_note(board, text, x, y) -> None:
    note = pcbnew.PCB_TEXT(board)
    note.SetText(text)
    note.SetPosition(point(x, y))
    note.SetLayer(pcbnew.F_SilkS)
    note.SetTextSize(point(0.8, 0.8))
    note.SetTextThickness(mm(0.12))
    note.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    board.Add(note)


def build_layout() -> None:
    board = pcbnew.LoadBoard(str(SOURCE))
    nets = {str(name): net for name, net in board.GetNetsByName().items()}
    footprints = {fp.GetReference(): fp for fp in board.Footprints()}

    move_footprint_artwork_to_fab(footprints)
    footprints["J_5V_IN"].FindPadByNumber("2").SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

    # Not used in the one-speaker MVP, so do not consume PCB area.
    for ref in ["J_SPK_R_OPT", "R_PCM_XSMT_PU"]:
        board.Remove(footprints.pop(ref))

    place(footprints, "J2_ESP", 25, 14)
    place(footprints, "J3_ESP", 50.4, 14)
    place(footprints, "J_AMB_L", 13, 14)
    place(footprints, "J_AMB_R", 13, 31)
    place(footprints, "J_VOICE", 13, 48)
    place(footprints, "JP_3V3_SRC", 18, 27)
    place(footprints, "C_MIC_3V3_0U1", 18, 20, layer=pcbnew.F_Cu)
    place(footprints, "C_MIC_3V3_1U", 18, 23, layer=pcbnew.F_Cu)
    place(footprints, "R_AMB_SD_PD", 19, 31, 90, pcbnew.F_Cu)
    place(footprints, "R_VOICE_SD_PD", 19, 60, 90, pcbnew.F_Cu)

    place(footprints, "J_PCM_MODULE", 43.5, 15, 270, pcbnew.B_Cu)
    place(footprints, "J_PAM_MODULE", 57, 48, 270, pcbnew.B_Cu)
    place(footprints, "J_SPK_L", 46, 65, layer=pcbnew.F_Cu)
    place(footprints, "J_5V_IN", 12, 65.5)
    place(footprints, "JP_DAC_VIN", 20, 66, layer=pcbnew.F_Cu)
    place(footprints, "C_PCM_VIN_0U1", 29, 13, 90, pcbnew.F_Cu)
    place(footprints, "C_PCM_VIN_10U", 33, 13, 90, pcbnew.F_Cu)
    place(footprints, "C_AMP_5V_0U1", 43, 60, 90, pcbnew.F_Cu)
    place(footprints, "C_AMP_5V_BULK", 47, 60, 90, pcbnew.F_Cu)
    place(footprints, "R_AMP_INL_PD", 31.5, 46, layer=pcbnew.F_Cu)
    place(footprints, "R_AMP_INR_PD", 40, 54.58, layer=pcbnew.F_Cu)

    add_outline(board)
    add_silkscreen_note(board, "SPK- NOT GND", 31, 68.7)
    layers = {"F": pcbnew.F_Cu, "G": pcbnew.In1_Cu, "I": pcbnew.In2_Cu, "B": pcbnew.B_Cu}
    path = lambda n, l, w, p: add_path(board, nets, layers, n, l, w, p)
    via = lambda n, x, y: add_via(board, nets, n, x, y)

    # 3.3V: default shunt selection is DEV_3V3 -> 3V3_AUDIO.
    path("DEV_3V3", "G", 0.4, [(25, 14), (18, 14), (18, 27)])
    path("3V3_AUDIO", "G", 0.4, [(20.54, 27), (20.54, 29.5), (16, 29.5), (16, 14), (13, 14)])
    path("3V3_AUDIO", "G", 0.4, [(16, 29.5), (16, 68), (25.08, 68), (25.08, 66)])
    path("3V3_AUDIO", "G", 0.4, [(16, 31), (13, 31)])
    path("3V3_AUDIO", "G", 0.4, [(16, 48), (13, 48)])
    path("3V3_AUDIO", "F", 0.3, [(17, 20), (16, 20)])
    path("3V3_AUDIO", "F", 0.3, [(17, 23), (16, 23)])
    via("3V3_AUDIO", 16, 20)
    via("3V3_AUDIO", 16, 23)

    # Ambient INMP441 pair.
    path("AMB_SD", "F", 0.25, [(25, 24.16), (13, 24.16)])
    path("AMB_SD", "F", 0.25, [(16, 24.16), (16, 41.16), (13, 41.16)])
    path("AMB_SD", "F", 0.25, [(19, 32), (16, 32), (16, 24.16)])
    path("MIC_BCLK", "I", 0.25, [(13, 19.08), (15, 19.08), (15, 36.86), (25, 36.86)])
    path("MIC_BCLK", "I", 0.25, [(13, 36.08), (15, 36.08)])
    path("MIC_WS", "B", 0.25, [(13, 21.62), (15, 21.62), (15, 38.62), (13, 38.62)])
    path("MIC_WS", "B", 0.25, [(15, 34.32), (25, 34.32)])

    # Voice INMP441 and PCM I2S.
    path("AUD_BCLK", "F", 0.25, [(25, 39.4), (23.5, 39.4), (23.5, 53.08), (13, 53.08)])
    path("AUD_BCLK", "I", 0.25, [(25, 39.4), (32, 39.4), (32, 18), (39.46, 18), (39.46, 16.5)])
    path("AUD_WS", "I", 0.25, [(25, 41.94), (21.5, 41.94), (21.5, 55.62), (13, 55.62)])
    path("AUD_WS", "F", 0.25, [(25, 41.94), (30, 41.94), (30, 18.5), (34.38, 18.5), (34.38, 16.5)])
    path("VOICE_SD", "B", 0.25, [(25, 26.7), (27, 26.7), (27, 61), (13, 61), (13, 58.16)])
    path("VOICE_SD", "F", 0.25, [(19, 61), (22, 61)])
    via("VOICE_SD", 22, 61)
    path("DAC_DIN", "F", 0.25, [(50.4, 19.08), (48, 19.08), (48, 33), (36.92, 33), (36.92, 16.5)])

    # PCM VIN jumper and PAM 5V rail.
    path("5V_IN", "B", 0.8, [(12, 65.5), (20, 65.5), (20, 66)])
    path("5V_IN", "B", 0.8, [(12, 65.5), (16, 65.5), (16, 69), (35, 69), (35, 61.96), (39, 61.96)])
    path("PCM_VIN", "B", 0.4, [(22.54, 66), (22.54, 67.5), (28, 67.5), (28, 16.5), (29.3, 16.5)])
    path("PCM_VIN", "F", 0.3, [(29, 14), (27, 14), (27, 16.5), (29.3, 16.5)])
    path("PCM_VIN", "F", 0.3, [(29, 14), (33, 14)])
    path("5V_IN", "F", 0.8, [(39, 61.96), (43, 61), (47, 61)])

    # PCM analog outputs to PAM. The pulldowns branch off, never sit inline.
    path("AMP_INL", "F", 0.25, [(42, 42.62), (39, 42.62), (39, 49.5)])
    path("AMP_INL", "F", 0.25, [(39, 45), (30.5, 45), (30.5, 46)])
    path("AMP_INR", "B", 0.25, [(42, 37.54), (36, 37.54), (36, 53.5)])
    path("AMP_INR", "F", 0.25, [(36, 53.5), (39, 53.5), (39, 54.58)])
    via("AMP_INR", 36, 53.5)

    # PAM BTL output: the minus line is explicitly isolated from every GND net.
    path("SPK_L_PLUS", "B", 0.8, [(55, 52.04), (57.6, 52.04), (57.6, 66.5), (47.5, 66.5), (47.5, 65), (46, 65)])
    path("SPK_L_MINUS_NOT_GND", "I", 0.8, [(55, 49.5), (57.6, 49.5), (57.6, 68.5), (44, 68.5), (44, 67.54), (46, 67.54)])

    pcbnew.SaveBoard(str(OUTPUT), board)


def add_ground_planes() -> None:
    board = pcbnew.LoadBoard(str(OUTPUT))
    nets = {str(name): net for name, net in board.GetNetsByName().items()}
    for layer in [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.B_Cu]:
        add_ground_zone(board, nets, layer)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(str(OUTPUT), board)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["build", "zones"])
    args = parser.parse_args()

    # Zone creation is deliberately a second KiCad Python process. The
    # pcbnew SWIG binding becomes unreliable after the large route build.
    if args.phase == "build":
        build_layout()
    else:
        add_ground_planes()
    print(OUTPUT)
