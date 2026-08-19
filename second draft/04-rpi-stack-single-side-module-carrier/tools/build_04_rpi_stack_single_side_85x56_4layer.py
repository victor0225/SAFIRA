r"""Generate the Raspberry Pi stack, single-module-side V10 carrier board.

Run with KiCad's bundled Python:
    "C:\Users\C\AppData\Local\Programs\KiCad\10.0\bin\python.exe" tools\\build_04_rpi_stack_single_side_85x56_4layer.py build
    "C:\Users\C\AppData\Local\Programs\KiCad\10.0\bin\python.exe" tools\\build_04_rpi_stack_single_side_85x56_4layer.py cleanup
    "C:\Users\C\AppData\Local\Programs\KiCad\10.0\bin\python.exe" tools\\build_04_rpi_stack_single_side_85x56_4layer.py zones
"""

import argparse
from pathlib import Path

import pcbnew


HERE = Path(__file__).resolve().parent.parent
SOURCE = HERE / "_4layer_stripped_for_compact_layout.kicad_pcb"
OUTPUT = HERE / "safira_04_rpi_stack_single_side_85x56_4layer_DRC0.kicad_pcb"

BOARD_LEFT = 0.0
BOARD_TOP = 0.0
BOARD_RIGHT = 85.0
BOARD_BOTTOM = 56.0
RPI_HOLES = [
    ("RPI_MH1", 3.5, 3.5),
    ("RPI_MH2", 61.5, 3.5),
    ("RPI_MH3", 3.5, 52.5),
    ("RPI_MH4", 61.5, 52.5),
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
    footprint = footprints[ref]
    origin = footprint.GetPosition()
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


def set_pad(footprint, number, x, y, net, shape=pcbnew.PAD_SHAPE_CIRCLE, drill=1.0, size=1.8):
    pad = pcbnew.PAD(footprint)
    pad.SetNumber(str(number))
    pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    pad.SetShape(shape)
    pad.SetSize(point(size, size))
    pad.SetDrillSize(point(drill, drill))
    pad.SetPosition(point(x, y))
    pad.SetLayerSet(pcbnew.LSET.AllCuMask())
    if net is not None:
        pad.SetNet(net)
    footprint.Add(pad)


def ensure_net(board, nets, name):
    if name not in nets:
        net = pcbnew.NETINFO_ITEM(board, name)
        board.Add(net)
        nets[name] = net
    return nets[name]


def add_line(footprint, x1, y1, x2, y2, layer=pcbnew.F_SilkS, width=0.12) -> None:
    line = pcbnew.PCB_SHAPE(footprint)
    line.SetShape(pcbnew.SHAPE_T_SEGMENT)
    line.SetLayer(layer)
    line.SetStart(point(x1, y1))
    line.SetEnd(point(x2, y2))
    line.SetWidth(mm(width))
    footprint.Add(line)


def add_fp_text(footprint, text, x, y, size=0.8, layer=pcbnew.F_Fab, angle=0) -> None:
    label = pcbnew.PCB_TEXT(footprint)
    label.SetText(text)
    label.SetPosition(point(x, y))
    label.SetLayer(layer)
    label.SetTextSize(point(size, size))
    label.SetTextThickness(mm(0.12))
    label.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    footprint.Add(label)


def add_board_note(board, text, x, y, size=0.8) -> None:
    note = pcbnew.PCB_TEXT(board)
    note.SetText(text)
    note.SetPosition(point(x, y))
    note.SetLayer(pcbnew.F_SilkS)
    note.SetTextSize(point(size, size))
    note.SetTextThickness(mm(0.12))
    note.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    board.Add(note)


def remove_footprint(board, footprints, ref) -> None:
    if ref in footprints:
        board.Remove(footprints.pop(ref))


def add_pcm5102a_module(board, nets, x, y) -> pcbnew.FOOTPRINT:
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference("J_PCM_MODULE")
    fp.SetValue("PCM5102A module socket, top-view")
    fp.SetLayer(pcbnew.F_Cu)
    fp.SetPosition(point(0, 0))
    for dx1, dy1, dx2, dy2 in [
        (x, y, x + 31.75, y),
        (x + 31.75, y, x + 31.75, y + 17.78),
        (x + 31.75, y + 17.78, x, y + 17.78),
        (x, y + 17.78, x, y),
    ]:
        add_line(fp, dx1, dy1, dx2, dy2, pcbnew.F_Fab, 0.10)
    input_pins = [
        # PCM5102A uses the documented 3-wire clock mode when SCK is held low.
        ("SCK", 1.5, 2.25, nets["GND"]),
        ("BCK", 1.5, 4.79, nets["AUD_BCLK"]),
        ("DIN", 1.5, 7.33, nets["DAC_DIN"]),
        ("LCK", 1.5, 9.87, nets["AUD_WS"]),
        ("GND", 1.5, 12.41, nets["GND"]),
        ("VIN", 1.5, 14.95, nets["PCM_VIN"]),
    ]
    top_pins = [
        # Pad 5 is the PCM module's own A3V3, not carrier 5 V. These nets
        # reproduce 1-L, 2-L, 3-H, 4-L without the rear HxL solder bridges.
        ("1", 8.00, 1.5, nets["GND"]),
        ("2", 10.54, 1.5, nets["GND"]),
        ("3", 13.08, 1.5, nets["PCM_A3V3"]),
        ("4", 15.62, 1.5, nets["GND"]),
        ("5", 18.16, 1.5, nets["PCM_A3V3"]),
        ("G1", 20.70, 1.5, nets["GND"]),
        ("R", 23.24, 1.5, nets["AMP_INR"]),
        ("G2", 25.78, 1.5, nets["GND"]),
        ("L", 28.32, 1.5, nets["AMP_INL"]),
    ]
    for name, dx, dy, net in input_pins + top_pins:
        shape = pcbnew.PAD_SHAPE_RECT if name in ("VIN", "1") else pcbnew.PAD_SHAPE_CIRCLE
        set_pad(fp, name, x + dx, y + dy, net, shape=shape, drill=1.0, size=1.8)
        add_fp_text(fp, name.replace("G1", "G").replace("G2", "G"), x + dx, y + dy - 2.0, size=0.65)
    add_fp_text(fp, "PCM5102A TOP", x + 16.0, y + 11.0, size=0.9, layer=pcbnew.F_Fab)
    board.Add(fp)
    return fp


def add_pam8403_module(board, nets, x, y) -> pcbnew.FOOTPRINT:
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference("J_PAM_MODULE")
    fp.SetValue("PAM8403 module socket, photo-fit")
    fp.SetLayer(pcbnew.F_Cu)
    fp.SetPosition(point(0, 0))
    for dx1, dy1, dx2, dy2 in [
        (x, y, x + 18.0, y),
        (x + 18.0, y, x + 18.0, y + 21.3),
        (x + 18.0, y + 21.3, x, y + 21.3),
        (x, y + 21.3, x, y),
    ]:
        add_line(fp, dx1, dy1, dx2, dy2, pcbnew.F_Fab, 0.10)
    pitch = 2.54
    xs = [x + 1.38 + pitch * index for index in range(7)]
    y_top = y + 0.35
    y_bottom = y_top + 18.6
    pads = [
        ("L-", xs[0], y_top, nets["SPK_L_MINUS_NOT_GND"]),
        ("L+", xs[1], y_top, nets["SPK_L_PLUS"]),
        ("R+", xs[5], y_top, nets["SPK_R_PLUS"]),
        ("R-", xs[6], y_top, nets["SPK_R_MINUS_NOT_GND"]),
        ("L", xs[0], y_bottom, nets["AMP_INL"]),
        ("G", xs[1], y_bottom, nets["GND"]),
        ("R", xs[2], y_bottom, nets["AMP_INR"]),
        ("5V+", xs[5], y_bottom, nets["5V_IN"]),
        ("5V-", xs[6], y_bottom, nets["GND"]),
    ]
    for name, px, py, net in pads:
        shape = pcbnew.PAD_SHAPE_RECT if name in ("L-", "L") else pcbnew.PAD_SHAPE_CIRCLE
        set_pad(fp, name, px, py, net, shape=shape, drill=1.0, size=1.85)
        label_y = py - 2.0 if py == y_top else py + 2.0
        add_fp_text(fp, name, px, label_y, size=0.6)
    add_fp_text(fp, "PAM8403 TOP", x + 9.0, y + 10.8, size=0.85, layer=pcbnew.F_Fab)
    board.Add(fp)
    return fp


def add_radial_capacitor(board, nets, ref, value, x, y) -> None:
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference(ref)
    fp.SetValue(value)
    fp.SetLayer(pcbnew.F_Cu)
    set_pad(fp, "1", x, y, nets["5V_IN"], shape=pcbnew.PAD_SHAPE_RECT, drill=1.0, size=2.2)
    set_pad(fp, "2", x + 5.0, y, nets["GND"], drill=1.0, size=2.2)
    add_fp_text(fp, "C100u +", x + 2.5, y + 2.4, size=0.75)
    board.Add(fp)


def add_mounting_hole(board, ref, x, y) -> None:
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference(ref)
    # M2 hardware needs a clearance hole, not a tight 2.0 mm nominal hole.
    fp.SetValue("Raspberry Pi M2 clearance 2.2mm")
    fp.SetLayer(pcbnew.F_Cu)
    pad = pcbnew.PAD(fp)
    pad.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
    pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    pad.SetSize(point(2.2, 2.2))
    pad.SetDrillSize(point(2.2, 2.2))
    pad.SetPosition(point(x, y))
    pad.SetLayerSet(pcbnew.LSET.AllCuMask())
    fp.Add(pad)
    board.Add(fp)


def move_footprint_artwork_to_fab(footprints) -> None:
    for footprint in footprints.values():
        footprint.GetField(1).SetVisible(False)
        footprint.GetField(2).SetVisible(False)
        for item in footprint.GraphicalItems():
            if item.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                item.SetLayer(pcbnew.F_Fab)


def build_layout() -> None:
    board = pcbnew.LoadBoard(str(SOURCE))
    nets = {str(name): net for name, net in board.GetNetsByName().items()}
    ensure_net(board, nets, "PCM_A3V3")
    footprints = {fp.GetReference(): fp for fp in board.Footprints()}
    for ref in ["J_AMB_L", "J_AMB_R", "J_VOICE", "J_SPK_L", "J_SPK_R_OPT", "J_5V_IN"]:
        footprints[ref].SetOrientationDegrees(0)
    for ref in ["J_AMB_L", "J_AMB_R", "J_VOICE"]:
        set_vertical_connector_pitch(footprints, ref, pins=5)
    for ref in ["J_SPK_L", "J_SPK_R_OPT", "J_5V_IN"]:
        set_vertical_connector_pitch(footprints, ref, pins=2)
    amb_r_clone = pcbnew.Cast_to_FOOTPRINT(footprints["C_MIC_3V3_0U1"].Duplicate(False))
    amb_r_clone.SetReference("C_AMB_R_0U1")
    board.Add(amb_r_clone)
    footprints["C_AMB_R_0U1"] = amb_r_clone
    voice_clone = pcbnew.Cast_to_FOOTPRINT(footprints["C_MIC_3V3_0U1"].Duplicate(False))
    voice_clone.SetReference("C_VOICE_0U1")
    board.Add(voice_clone)
    footprints["C_VOICE_0U1"] = voice_clone
    move_footprint_artwork_to_fab(footprints)
    remove_footprint(board, footprints, "J_PCM_MODULE")
    remove_footprint(board, footprints, "J_PAM_MODULE")
    remove_footprint(board, footprints, "C_AMP_5V_BULK")
    remove_footprint(board, footprints, "R_PCM_XSMT_PU")
    right_speaker = footprints.pop("J_SPK_R_OPT")
    right_speaker.SetReference("J_SPK_R")
    footprints["J_SPK_R"] = right_speaker
    amb_l_cap = footprints.pop("C_MIC_3V3_0U1")
    amb_l_cap.SetReference("C_AMB_L_0U1")
    footprints["C_AMB_L_0U1"] = amb_l_cap
    footprints["C_MIC_3V3_1U"].SetReference("C_MIC_BULK_1U")
    footprints["C_MIC_BULK_1U"] = footprints.pop("C_MIC_3V3_1U")
    place(footprints, "J2_ESP", 17.0, 5.0, layer=pcbnew.F_Cu)
    place(footprints, "J3_ESP", 42.4, 5.0, layer=pcbnew.F_Cu)
    place(footprints, "J_AMB_L", 8.0, 10.0, layer=pcbnew.F_Cu)
    place(footprints, "J_AMB_R", 8.0, 25.0, layer=pcbnew.F_Cu)
    place(footprints, "J_VOICE", 8.0, 40.0, layer=pcbnew.F_Cu)
    place(footprints, "JP_3V3_SRC", 28.0, 51.0, layer=pcbnew.F_Cu)
    place(footprints, "C_AMB_L_0U1", 10.5, 11.2, layer=pcbnew.F_Cu)
    place(footprints, "C_AMB_R_0U1", 10.5, 26.2, layer=pcbnew.F_Cu)
    place(footprints, "C_VOICE_0U1", 10.5, 41.2, layer=pcbnew.F_Cu)
    place(footprints, "C_MIC_BULK_1U", 36.0, 53.0, layer=pcbnew.F_Cu)
    place(footprints, "R_AMB_SD_PD", 6.0, 37.0, 90, pcbnew.F_Cu)
    place(footprints, "R_VOICE_SD_PD", 12.0, 53.0, 90, pcbnew.F_Cu)
    add_pcm5102a_module(board, nets, 52.0, 5.0)
    add_pam8403_module(board, nets, 60.0, 30.0)
    place(footprints, "J_SPK_L", 82.0, 24.0, layer=pcbnew.F_Cu)
    place(footprints, "J_SPK_R", 82.0, 37.0, layer=pcbnew.F_Cu)
    place(footprints, "J_5V_IN", 82.0, 50.0, layer=pcbnew.F_Cu)
    place(footprints, "JP_DAC_VIN", 46.0, 49.0, layer=pcbnew.F_Cu)
    place(footprints, "C_PCM_VIN_0U1", 57.0, 23.0, 90, pcbnew.F_Cu)
    place(footprints, "C_PCM_VIN_10U", 61.0, 23.0, 90, pcbnew.F_Cu)
    place(footprints, "C_AMP_5V_0U1", 76.0, 52.0, layer=pcbnew.F_Cu)
    footprints["C_AMP_5V_0U1"].SetReference("C_AMP_5V_1U")
    footprints["C_AMP_5V_0U1"].SetValue("1uF 10V X7R 0805")
    footprints["C_AMP_5V_1U"] = footprints.pop("C_AMP_5V_0U1")
    add_radial_capacitor(board, nets, "C_AMP_5V_100U", "100uF 16V radial 5mm", 73.0, 53.0)
    place(footprints, "R_AMP_INL_PD", 54.0, 52.0, layer=pcbnew.F_Cu)
    place(footprints, "R_AMP_INR_PD", 54.0, 54.0, layer=pcbnew.F_Cu)
    add_outline(board)
    for ref, x, y in RPI_HOLES:
        add_mounting_hole(board, ref, x, y)
    add_board_note(board, "FRONT: ESP32 + PCM + PAM MODULE SIDE", 42.5, 2.0, size=0.8)
    add_board_note(board, "RPI holes 58x49mm", 72.0, 3.5, size=0.8)
    add_board_note(board, "5V IN + -", 78.5, 47.5, size=0.8)
    add_board_note(board, "L SPK + -", 78.5, 21.5, size=0.8)
    add_board_note(board, "R SPK + -", 78.5, 34.5, size=0.8)
    add_board_note(board, "SPK- NOT GND", 72.0, 55.0, size=1.0)
    add_board_note(board, "PCM5102A", 68.0, 24.5, size=0.8)
    add_board_note(board, "PAM8403", 69.0, 28.0, size=0.8)
    layers = {"F": pcbnew.F_Cu, "G": pcbnew.In1_Cu, "I": pcbnew.In2_Cu, "B": pcbnew.B_Cu}
    path = lambda n, l, w, p: add_path(board, nets, layers, n, l, w, p)
    # 3.3 V source selection. Pad 1 and pad 2 stay isolated until a shunt is fitted.
    path("DEV_3V3", "B", 0.4, [(17, 5), (25, 5), (25, 51), (28, 51)])
    path("3V3_AUDIO", "B", 0.4, [(30.54, 51), (30.54, 54.5), (6.5, 54.5), (6.5, 10), (8, 10)])
    path("3V3_AUDIO", "B", 0.4, [(6.5, 25), (8, 25)])
    path("3V3_AUDIO", "B", 0.4, [(6.5, 40), (8, 40)])
    path("3V3_AUDIO", "F", 0.25, [(8, 10), (9.5, 11.2)])
    path("3V3_AUDIO", "F", 0.25, [(8, 25), (9.5, 26.2)])
    path("3V3_AUDIO", "F", 0.25, [(8, 40), (9.5, 41.2)])
    path("3V3_AUDIO", "F", 0.3, [(30.54, 51), (30.54, 53), (35, 53)])
    path("3V3_AUDIO", "I", 0.4, [(30.54, 51), (30.54, 55), (51.08, 55), (51.08, 49)])

    # Ambient INMP441 pair on shared I2S0.
    path("AMB_SD", "G", 0.25, [(17, 15.16), (13, 15.16), (13, 20), (8, 20)])
    path("AMB_SD", "G", 0.25, [(13, 20), (13, 35), (8, 35)])
    path("AMB_SD", "F", 0.25, [(8, 35), (8, 38), (6, 38)])
    path("MIC_BCLK", "B", 0.25, [(17, 27.86), (14.5, 27.86), (14.5, 15), (8, 15)])
    path("MIC_BCLK", "B", 0.25, [(14.5, 27.86), (14.5, 30), (8, 30)])
    path("MIC_WS", "I", 0.25, [(17, 25.32), (15.5, 25.32), (15.5, 17.5), (8, 17.5)])
    path("MIC_WS", "I", 0.25, [(15.5, 25.32), (15.5, 32.5), (8, 32.5)])

    # Voice INMP441 and PCM I2S share the tested timing bus.
    path("AUD_BCLK", "G", 0.25, [(17, 30.4), (14.5, 30.4), (14.5, 45), (8, 45)])
    path("AUD_BCLK", "F", 0.25, [(17, 30.4), (25, 30.4), (25, 2.5), (50, 2.5), (50, 9.79), (53.5, 9.79)])
    path("AUD_WS", "B", 0.25, [(17, 32.94), (14.0, 32.94), (14.0, 47.5), (8, 47.5)])
    path("AUD_WS", "I", 0.25, [(17, 32.94), (27, 32.94), (27, 3.8), (55.5, 3.8), (55.5, 14.87), (53.5, 14.87)])
    path("VOICE_SD", "F", 0.25, [(17, 17.7), (10.5, 17.7), (10.5, 50), (8, 50)])
    path("VOICE_SD", "F", 0.25, [(8, 50), (8, 54), (12, 54)])
    path("DAC_DIN", "B", 0.25, [(42.4, 10.08), (48, 10.08), (48, 12.33), (53.5, 12.33)])

    # Route PCM module pad 5 (its regulated A3V3) to pad 3 (XSMT high).
    # The trace uses the signal-only inner layer to pass pad 4 cleanly.
    path("PCM_A3V3", "I", 0.25, [(65.08, 6.5), (65.08, 9.0), (70.16, 9.0), (70.16, 6.5)])

    # PCM and PAM power rails. Keep high-current 5 V paths short and away from speaker outputs.
    path("5V_IN", "F", 1.0, [(82, 50), (82, 46), (74.08, 46), (74.08, 48.95)])
    path("5V_IN", "F", 0.8, [(74.08, 48.95), (74.08, 50.5), (75, 50.5), (75, 52)])
    path("5V_IN", "B", 1.0, [(82, 50), (84, 50), (84, 55), (73, 55), (73, 53)])
    path("5V_IN", "B", 0.6, [(82, 50), (84, 50), (84, 55), (46, 55), (46, 49)])
    path("PCM_VIN", "B", 0.4, [(48.54, 49), (48.54, 24.5), (53.5, 24.5), (53.5, 19.95)])
    path("PCM_VIN", "F", 0.3, [(53.5, 19.95), (55, 19.95), (55, 24), (57, 24)])
    path("PCM_VIN", "F", 0.3, [(57, 24), (61, 24)])

    # PCM analog outputs to PAM inputs. L/R avoid the PAM speaker-output pads.
    path("AMP_INL", "G", 0.25, [(80.32, 6.5), (80.32, 23), (58, 23), (58, 48.95), (61.38, 48.95)])
    path("AMP_INL", "F", 0.25, [(61.38, 48.95), (53, 48.95), (53, 52)])
    path("AMP_INR", "F", 0.25, [(75.24, 6.5), (75.24, 25.5), (67, 25.5), (67, 48.95), (66.46, 48.95)])
    add_via(board, nets, "AMP_INR", 53.4, 54)
    path("AMP_INR", "I", 0.25, [(66.46, 48.95), (66.46, 47.0), (53.4, 47.0), (53.4, 54)])
    path("AMP_INR", "F", 0.25, [(53.4, 54), (53, 54)])
    path("GND", "F", 0.3, [(55, 52), (55, 54)])
    path("GND", "F", 0.3, [(6, 36), (4.5, 36), (4.5, 27.5), (8, 27.5)])

    # PAM BTL speaker outputs. Speaker minus nets remain isolated from GND.
    path("SPK_L_PLUS", "B", 1.0, [(63.92, 30.35), (63.92, 24), (82, 24)])
    path("SPK_L_MINUS_NOT_GND", "I", 1.0, [(61.38, 30.35), (61.38, 26.5), (82, 26.5)])
    path("SPK_R_PLUS", "B", 1.0, [(74.08, 30.35), (74.08, 37), (82, 37)])
    path("SPK_R_MINUS_NOT_GND", "I", 1.0, [(76.62, 30.35), (76.62, 39.5), (82, 39.5)])

    pcbnew.SaveBoard(str(OUTPUT), board)


def add_ground_planes() -> None:
    board = pcbnew.LoadBoard(str(OUTPUT))
    nets = {str(name): net for name, net in board.GetNetsByName().items()}
    for zone in list(board.Zones()):
        board.Remove(zone)
    for layer in [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.B_Cu]:
        add_ground_zone(board, nets, layer)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(str(OUTPUT), board)


def cleanup_fields() -> None:
    board = pcbnew.LoadBoard(str(OUTPUT))
    for fp in board.Footprints():
        if fp.GetReference().startswith("RPI_MH"):
            fp.Reference().SetVisible(False)
            fp.Value().SetVisible(False)
        elif fp.GetReference() in ("J_PCM_MODULE", "J_PAM_MODULE"):
            fp.Reference().SetVisible(False)
            fp.Value().SetVisible(False)
        else:
            fp.Reference().SetVisible(False)
            fp.Value().SetVisible(False)
        for pad in fp.Pads():
            if pad.GetNetname() == "GND":
                pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    pcbnew.SaveBoard(str(OUTPUT), board)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["build", "cleanup", "zones"])
    args = parser.parse_args()
    if args.phase == "build":
        build_layout()
    elif args.phase == "cleanup":
        cleanup_fields()
    else:
        add_ground_planes()
    print(OUTPUT)



