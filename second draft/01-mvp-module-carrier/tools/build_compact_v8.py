r"""Generate the 55 x 74 mm stereo module-carrier mechanical V8 board.

Run this with KiCad's bundled Python, not the system Python:
    "C:\Users\C\AppData\Local\Programs\KiCad\10.0\bin\python.exe" tools\build_compact_v8.py build
    "C:\Users\C\AppData\Local\Programs\KiCad\10.0\bin\python.exe" tools\build_compact_v8.py zones
"""

import argparse
from pathlib import Path

import pcbnew


HERE = Path(__file__).resolve().parent.parent
SOURCE = HERE / "_4layer_stripped_for_compact_layout.kicad_pcb"
OUTPUT = HERE / "safira_mvp_module_carrier_stereo_v8_55x74_4layer.kicad_pcb"

BOARD_LEFT = 7.0
BOARD_TOP = 7.0
BOARD_RIGHT = 62.0
BOARD_BOTTOM = 81.0
MOUNTING_HOLE_DRILL = 3.2
MOUNTING_HOLES = [
    ("MH1", 9.75, 9.75),
    ("MH2", 59.25, 9.75),
    ("MH3", 9.75, 78.25),
    ("MH4", 59.25, 78.25),
]


def mm(value: float) -> int:
    return pcbnew.FromMM(value)


def point(x: float, y: float) -> pcbnew.VECTOR2I:
    return pcbnew.VECTOR2I(mm(x), mm(y))


def add_outline(board: pcbnew.BOARD) -> None:
    for start, end in [
        ((BOARD_LEFT, BOARD_TOP), (BOARD_RIGHT, BOARD_TOP)),
        ((BOARD_RIGHT, BOARD_TOP), (BOARD_RIGHT, BOARD_BOTTOM)),
        ((BOARD_RIGHT, BOARD_BOTTOM), (BOARD_LEFT, BOARD_BOTTOM)),
        ((BOARD_LEFT, BOARD_BOTTOM), (BOARD_LEFT, BOARD_TOP)),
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


def set_vertical_connector_pitch(footprints, ref, pins, pitch=2.50) -> None:
    """Set an external harness header to the selected 2.50 mm XH pitch.

    The ESP32/PCM/PAM module sockets remain 2.54 mm. Only the headset and UPS
    harness connectors use this helper.
    """
    footprint = footprints[ref]
    origin = footprint.GetPosition()
    # FindPadByNumber remains stable after the layout code mutates footprint
    # graphics, while KiCad 10's Pads() iterator can become a raw SWIG proxy.
    for index in range(pins):
        pad = footprint.FindPadByNumber(str(index + 1))
        pad.SetPosition(point(pcbnew.ToMM(origin.x), pcbnew.ToMM(origin.y) + index * pitch))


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
    for xy in [
        (BOARD_LEFT + 0.5, BOARD_TOP + 0.5),
        (BOARD_RIGHT - 0.5, BOARD_TOP + 0.5),
        (BOARD_RIGHT - 0.5, BOARD_BOTTOM - 0.5),
        (BOARD_LEFT + 0.5, BOARD_BOTTOM - 0.5),
    ]:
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


def add_radial_capacitor(board, nets, ref, value, x, y) -> None:
    """Add a 5 mm-pitch, 6.3 mm diameter radial electrolytic footprint.

    This is deliberately a PTH footprint: it matches the selected 100 uF 16 V
    radial capacitor and is not a generic 0805 placeholder.
    """
    footprint = pcbnew.FOOTPRINT(board)
    footprint.SetReference(ref)
    footprint.SetValue(value)
    footprint.SetPosition(point(x, y))

    for number, offset_x, net_name, shape in [
        ("1", 0.0, "5V_IN", pcbnew.PAD_SHAPE_RECT),
        ("2", 5.0, "GND", pcbnew.PAD_SHAPE_CIRCLE),
    ]:
        pad = pcbnew.PAD(footprint)
        pad.SetNumber(number)
        pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        pad.SetShape(shape)
        pad.SetSize(point(2.2, 2.2))
        pad.SetDrillSize(point(1.0, 1.0))
        pad.SetLayerSet(pcbnew.LSET.AllCuMask())
        pad.SetPosition(point(x + offset_x, y))
        pad.SetNet(nets[net_name])
        footprint.Add(pad)

    board.Add(footprint)


def add_mounting_hole(board: pcbnew.BOARD, ref: str, x: float, y: float) -> None:
    """Add an unplated 3.2 mm M3 clearance hole with no electrical net."""
    footprint = pcbnew.FOOTPRINT(board)
    footprint.SetReference(ref)
    footprint.SetValue("M3 NPTH 3.2mm")
    footprint.SetPosition(point(x, y))

    pad = pcbnew.PAD(footprint)
    pad.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
    pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    pad.SetSize(point(MOUNTING_HOLE_DRILL, MOUNTING_HOLE_DRILL))
    pad.SetDrillSize(point(MOUNTING_HOLE_DRILL, MOUNTING_HOLE_DRILL))
    pad.SetPosition(point(x, y))
    pad.SetLayerSet(pcbnew.LSET.AllCuMask())
    footprint.Add(pad)
    board.Add(footprint)


def build_layout() -> None:
    board = pcbnew.LoadBoard(str(SOURCE))
    nets = {str(name): net for name, net in board.GetNetsByName().items()}
    footprints = {fp.GetReference(): fp for fp in board.Footprints()}

    # Alter pad offsets before KiCad's board mutation APIs are used. The later
    # footprint placement preserves these 2.50 mm relative pad positions.
    for ref in ["J_AMB_L", "J_AMB_R", "J_VOICE", "J_SPK_L", "J_SPK_R_OPT", "J_5V_IN"]:
        footprints[ref].SetOrientationDegrees(0)
    for ref in ["J_AMB_L", "J_AMB_R", "J_VOICE"]:
        set_vertical_connector_pitch(footprints, ref, pins=5)
    for ref in ["J_SPK_L", "J_SPK_R_OPT", "J_5V_IN"]:
        set_vertical_connector_pitch(footprints, ref, pins=2)

    # KiCad 10's footprint Duplicate wrapper remains type-safe only before the
    # board artwork mutation below. Create the two extra 0.1 uF footprints now.
    ambient_right_clone = footprints["C_MIC_3V3_0U1"].Duplicate(False)
    ambient_right_cap = pcbnew.Cast_to_FOOTPRINT(ambient_right_clone)
    ambient_right_cap.SetReference("C_AMB_R_0U1")
    board.Add(ambient_right_cap)
    footprints["C_AMB_R_0U1"] = ambient_right_cap
    voice_clone = footprints["C_MIC_3V3_0U1"].Duplicate(False)
    voice_cap = pcbnew.Cast_to_FOOTPRINT(voice_clone)
    voice_cap.SetReference("C_VOICE_0U1")
    board.Add(voice_cap)
    footprints["C_VOICE_0U1"] = voice_cap

    move_footprint_artwork_to_fab(footprints)
    footprints["J_5V_IN"].FindPadByNumber("2").SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

    # The raw PCM module configuration is kept on its own tested module board.
    # V7 uses both PAM channels, so the former optional right speaker header stays.
    for ref in ["R_PCM_XSMT_PU"]:
        board.Remove(footprints.pop(ref))
    right_speaker = footprints.pop("J_SPK_R_OPT")
    right_speaker.SetReference("J_SPK_R")
    footprints["J_SPK_R"] = right_speaker

    # One 0.1 uF X7R capacitor per INMP441 harness, plus one shared 1 uF bulk cap.
    ambient_left_cap = footprints.pop("C_MIC_3V3_0U1")
    ambient_left_cap.SetReference("C_AMB_L_0U1")
    footprints["C_AMB_L_0U1"] = ambient_left_cap
    footprints["C_MIC_3V3_1U"].SetReference("C_MIC_BULK_1U")
    footprints["C_MIC_BULK_1U"] = footprints.pop("C_MIC_3V3_1U")

    place(footprints, "J2_ESP", 25, 14)
    place(footprints, "J3_ESP", 50.4, 14)
    place(footprints, "J_AMB_L", 13, 14)
    place(footprints, "J_AMB_R", 13, 31)
    place(footprints, "J_VOICE", 13, 48)
    place(footprints, "JP_3V3_SRC", 18, 27)
    place(footprints, "C_AMB_L_0U1", 18, 20, layer=pcbnew.F_Cu)
    place(footprints, "C_AMB_R_0U1", 18, 37, layer=pcbnew.F_Cu)
    place(footprints, "C_VOICE_0U1", 18, 54, layer=pcbnew.F_Cu)
    place(footprints, "C_MIC_BULK_1U", 18, 23, layer=pcbnew.F_Cu)
    place(footprints, "R_AMB_SD_PD", 19, 31, 90, pcbnew.F_Cu)
    place(footprints, "R_VOICE_SD_PD", 19, 60, 90, pcbnew.F_Cu)

    place(footprints, "J_PCM_MODULE", 43.5, 15, 270, pcbnew.B_Cu)
    place(footprints, "J_PAM_MODULE", 57, 48, 270, pcbnew.B_Cu)
    pam = footprints["J_PAM_MODULE"]
    for pad_number in ["6", "7", "8", "9"]:
        pad = pam.FindPadByNumber(pad_number)
        pad.SetPosition(point(57.3, pcbnew.ToMM(pad.GetPosition().y)))
    place(footprints, "J_SPK_L", 43, 69, layer=pcbnew.F_Cu)
    place(footprints, "J_SPK_R", 54, 69, layer=pcbnew.F_Cu)
    place(footprints, "J_5V_IN", 12, 73)
    place(footprints, "JP_DAC_VIN", 20, 73.5, layer=pcbnew.F_Cu)
    place(footprints, "C_PCM_VIN_0U1", 29, 13, 90, pcbnew.F_Cu)
    place(footprints, "C_PCM_VIN_10U", 33, 13, 90, pcbnew.F_Cu)
    place(footprints, "C_AMP_5V_0U1", 43, 60, 90, pcbnew.F_Cu)
    footprints["C_AMP_5V_0U1"].SetReference("C_AMP_5V_1U")
    footprints["C_AMP_5V_1U"] = footprints.pop("C_AMP_5V_0U1")
    # Replace the earlier generic SMD placeholder with a true 5 mm PTH footprint.
    board.Remove(footprints.pop("C_AMP_5V_BULK"))
    add_radial_capacitor(board, nets, "C_AMP_5V_100U", "100uF 16V radial 5mm", 32, 72)
    place(footprints, "R_AMP_INL_PD", 31.5, 46, layer=pcbnew.F_Cu)
    place(footprints, "R_AMP_INR_PD", 40, 54.58, layer=pcbnew.F_Cu)

    add_outline(board)
    for ref, x, y in MOUNTING_HOLES:
        add_mounting_hole(board, ref, x, y)
    add_silkscreen_note(board, "5V IN  +  -", 15, 70.2)
    add_silkscreen_note(board, "L SPK  +  -", 41.7, 66.2)
    add_silkscreen_note(board, "R SPK  +  -", 52.8, 66.2)
    add_silkscreen_note(board, "SPK- NOT GND", 45, 75.8)
    add_silkscreen_note(board, "C100u +", 34.5, 75.8)
    layers = {"F": pcbnew.F_Cu, "G": pcbnew.In1_Cu, "I": pcbnew.In2_Cu, "B": pcbnew.B_Cu}
    path = lambda n, l, w, p: add_path(board, nets, layers, n, l, w, p)
    via = lambda n, x, y: add_via(board, nets, n, x, y)

    # 3.3V: default shunt selection is DEV_3V3 -> 3V3_AUDIO.
    path("DEV_3V3", "G", 0.4, [(25, 14), (18, 14), (18, 27)])
    path("3V3_AUDIO", "G", 0.4, [(20.54, 27), (20.54, 29.5), (16, 29.5), (16, 14), (13, 14)])
    path("3V3_AUDIO", "G", 0.4, [(16, 29.5), (16, 31), (13, 31)])
    path("3V3_AUDIO", "G", 0.4, [(16, 31), (16, 48), (13, 48)])
    path("3V3_AUDIO", "G", 0.4, [(16, 48), (16, 76.5), (25.08, 76.5), (25.08, 73.5)])
    path("3V3_AUDIO", "G", 0.3, [(16, 18), (17, 18)])
    path("3V3_AUDIO", "G", 0.3, [(16, 22.75), (14, 22.75)])
    path("3V3_AUDIO", "G", 0.3, [(16, 42), (15, 42)])
    path("3V3_AUDIO", "F", 0.3, [(17, 20), (17, 18)])
    path("3V3_AUDIO", "F", 0.3, [(17, 23), (17, 22.75), (14, 22.75)])
    path("3V3_AUDIO", "F", 0.3, [(17, 37), (17, 42), (15, 42)])
    path("3V3_AUDIO", "F", 0.3, [(17, 54), (16, 54)])
    via("3V3_AUDIO", 17, 18)
    via("3V3_AUDIO", 14, 22.75)
    via("3V3_AUDIO", 15, 42)
    via("3V3_AUDIO", 16, 54)

    # Ambient INMP441 pair.
    path("AMB_SD", "F", 0.25, [(25, 24), (13, 24)])
    path("AMB_SD", "F", 0.25, [(16, 24), (16, 41), (13, 41)])
    path("AMB_SD", "F", 0.25, [(19, 32), (16, 32), (16, 24)])
    path("MIC_BCLK", "I", 0.25, [(13, 19), (15, 19), (15, 36), (25, 36)])
    path("MIC_BCLK", "I", 0.25, [(13, 36), (15, 36)])
    path("MIC_WS", "B", 0.25, [(13, 21.5), (15, 21.5), (15, 38.5), (13, 38.5)])
    path("MIC_WS", "B", 0.25, [(15, 34.32), (25, 34.32)])

    # Voice INMP441 and PCM I2S.
    path("AUD_BCLK", "F", 0.25, [(25, 39.4), (23.5, 39.4), (23.5, 53), (13, 53)])
    path("AUD_BCLK", "I", 0.25, [(25, 39.4), (32, 39.4), (32, 18), (39.46, 18), (39.46, 16.5)])
    path("AUD_WS", "I", 0.25, [(25, 41.94), (21.5, 41.94), (21.5, 55.5), (13, 55.5)])
    path("AUD_WS", "F", 0.25, [(25, 41.94), (30, 41.94), (30, 18.5), (34.38, 18.5), (34.38, 16.5)])
    path("VOICE_SD", "B", 0.25, [(25, 26.7), (27, 26.7), (27, 61), (13, 61), (13, 58)])
    path("VOICE_SD", "F", 0.25, [(19, 61), (22, 61)])
    via("VOICE_SD", 22, 61)
    path("DAC_DIN", "F", 0.25, [(50.4, 19.08), (48, 19.08), (48, 33), (36.92, 33), (36.92, 16.5)])

    # PCM VIN jumper and PAM 5V rail.
    path("5V_IN", "B", 1.0, [(12, 73), (20, 73), (20, 73.5)])
    path("5V_IN", "B", 1.0, [(12, 73), (16, 73), (16, 76.5), (35, 76.5), (35, 61.96), (39, 61.96)])
    path("5V_IN", "B", 1.0, [(32, 72), (32, 76.5)])
    path("PCM_VIN", "B", 0.4, [(22.54, 73.5), (22.54, 75.5), (28, 75.5), (28, 16.5), (29.3, 16.5)])
    path("PCM_VIN", "F", 0.3, [(29, 14), (27, 14), (27, 16.5), (29.3, 16.5)])
    path("PCM_VIN", "F", 0.3, [(29, 14), (33, 14)])
    path("5V_IN", "F", 1.0, [(39, 61.96), (43, 61)])

    # PCM analog outputs to PAM. The pulldowns branch off, never sit inline.
    path("AMP_INL", "F", 0.25, [(42, 42.62), (39, 42.62), (39, 49.5)])
    path("AMP_INL", "F", 0.25, [(39, 45), (30.5, 45), (30.5, 46)])
    path("AMP_INR", "B", 0.25, [(42, 37.54), (36, 37.54), (36, 53.5)])
    path("AMP_INR", "F", 0.25, [(36, 53.5), (39, 53.5), (39, 54.58)])
    via("AMP_INR", 36, 53.5)

    # PAM BTL output: the minus line is explicitly isolated from every GND net.
    path("SPK_L_PLUS", "B", 1.0, [(57.3, 52.04), (57, 52.04), (57, 67), (43, 67), (43, 69)])
    path("SPK_L_MINUS_NOT_GND", "I", 1.0, [(57.3, 49.5), (52, 49.5), (52, 72.7), (43, 72.7), (43, 71.5)])
    path("SPK_R_PLUS", "F", 1.0, [(57.3, 61.96), (52, 61.96), (52, 68), (54, 68), (54, 69)])
    path("SPK_R_MINUS_NOT_GND", "I", 1.0, [(57.3, 64.5), (57.5, 64.5), (57.5, 74.5), (54, 74.5), (54, 71.5)])

    pcbnew.SaveBoard(str(OUTPUT), board)


def add_ground_planes() -> None:
    board = pcbnew.LoadBoard(str(OUTPUT))
    nets = {str(name): net for name, net in board.GetNetsByName().items()}
    for layer in [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.B_Cu]:
        add_ground_zone(board, nets, layer)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(str(OUTPUT), board)


def hide_generated_field_text() -> None:
    """Hide reference/value fields after a fresh board reload.

    KiCad 10 exposes freshly constructed footprint fields as a raw SWIG proxy,
    but exposes them normally after saving and loading the board again.
    """
    board = pcbnew.LoadBoard(str(OUTPUT))
    capacitor = next(fp for fp in board.Footprints() if fp.GetReference() == "C_AMP_5V_100U")
    capacitor.Reference().SetVisible(False)
    capacitor.Value().SetVisible(False)
    for footprint in board.Footprints():
        if footprint.GetReference().startswith("MH"):
            footprint.Reference().SetVisible(False)
            footprint.Value().SetVisible(False)
    pcbnew.SaveBoard(str(OUTPUT), board)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["build", "cleanup", "zones"])
    args = parser.parse_args()

    # Zone creation is deliberately a second KiCad Python process. The
    # pcbnew SWIG binding becomes unreliable after the large route build.
    if args.phase == "build":
        build_layout()
    elif args.phase == "cleanup":
        hide_generated_field_text()
    else:
        add_ground_planes()
    print(OUTPUT)
