import closet, closet_xlsx
from version import API_VERSION
NOTES = [
 "Calculations use 18.2mm for 18mm boards and 16.2mm for 16mm boards (taken from the carcass side panels). Standard parts are formulas on the cabinet W / D / H (same as your template); variable parts (fascia, fillers, baseboards, cover panels, bottom cover panels, worktops, modesty panels, corner posts, drawer parts) are measured from the SKP.",
 "Exterior = exposed panel sides (1mm edging). Interior = hidden panel sides (0.5mm edging). Bubble edging (0.6-0.8mm) is rounded to 0.5mm in the calculation and is used on the front edge of cabinets with doors.",
 "Doors with pre-milling: cut size = finish - edging + 0.5mm per edge (+1mm per dimension).",
 "Grooves are read from the SKP geometry: a groove with a board seated in it is a BACKING groove (9mm backing = 10mm, 6mm = 7.5mm, 3mm = 5mm wide, always 5mm deep); a groove with no board through it is an LED groove (shown as w/ LED.Groove in red). Backing size = inside size + 2 x 5mm groove depth; base cabinets are grooved on the side panels only.",
 "Brace = the panel at the back of the carcass behind the backing.",
 "Solid backing (a full 18.2mm / 16.2mm board at the rear): no backing groove on any panel, and the backing is calculated as J - 2T x L - 2T with 0.5mm interior edging. Backing is found by its position at the rear; a front panel is a tall board at the front.",
 "Grain: VG = vertical grain flow, HG = horizontal grain flow (exterior board parts only).",
 "ELEVATION letters are suggested from how the model is laid out. Fascia, baseboards, fillers and cover panels are placed in the nearest elevation by position - please check.",
 "Formulas: one general formula per part, the same in every block. Blue numbers are inputs (measured from the SKP, QTY per cabinet, board thickness, pre-mill); black cells are formulas. Cut size = finish size - edge thickness (looked up from the edge cells and the EDGE TYPE table) + 2 x pre-mill, so changing an edge type updates the cut size. Corner cabinets: front panel = J - (door + 2) - T, pelmet = door + 2 - 2T.",
 "Items marked CHECK or flagged in the API need confirmation (for example the 3 back braces found in the closet carcasses of the SKP).",
 "Material names, job details and edge banding types follow your template. Sizes come straight from the SKP geometry (converted to mm).",
]
def run(raw):
    res = closet.build(raw)
    if not res: return None
    bl = closet.blocks(res)
    return res, bl

def to_json(res, bl):
    def part(x, blk):
        rem = x['remarks']
        if x['grain']: rem = (rem + " | " if rem else "") + x['grain']
        e = x['edges']
        return dict(qty=x['qty'] * blk['qty'], qty_per_cabinet=x['qty'], description=x['desc'], finish_w=x['W_val'], finish_dh=x['DH_val'],
                    material=x['mat'], cut_w=x['cut_w'], cut_dh=x['cut_dh'],
                    edge=dict(rear=e[0].replace("\n", " "), top_left=e[1].replace("\n", " "), bot_right=e[2].replace("\n", " "), front=e[3].replace("\n", " ")),
                    grain=x['grain'], remarks=rem, red=x['red'], flag=x['flag'],
                    formula=dict(finish_w=x['W'], finish_dh=x['DH'], cut_w=f"finish_w - {x['dw']:g}" + (f" + {x['pm']:g}" if x['pm'] else ""),
                                 cut_dh=f"finish_dh - {x['dd']:g}" + (f" + {x['pm']:g}" if x['pm'] else "")))
    def diag(b):
        m = b.get('meta')
        if not m: return None
        names = [x['desc'] for x in b['rows']]
        return dict(backing=("solid %gmm board (no groove)" % m['tb']) if m.get('solid') else (("%gmm backing in groove" % m['tb']) if m['tb'] else "none found"),
                    front_panels=sum(x['qty'] for x in b['rows'] if x['desc'] == 'Front Panel'),
                    braces=sum(x['qty'] for x in b['rows'] if x['desc'] == 'Brace'),
                    grooved_panels=sum(1 for n in names if 'Groove' in n), board_thickness_calc=m['T'])
    def block(b):
        return dict(name=b['name'], elev=b['elev'], qty=b['qty'], W=b['W'], D=b['D'], H=b['H'], cabinet_type=b['kind'],
                    diagnostics=diag(b), parts=[part(x, b) for x in b['rows']])
    s1 = [block(b) for b in bl if b['kind'] == 'cabinet']
    s2 = [block(b) for b in bl if b['kind'] != 'cabinet']
    total = sum(p['qty'] for b in s1 + s2 for p in b['parts'])
    return dict(engine="closet", api_version=API_VERSION, summary=dict(cabinets=len(res['cabs']), elevations=len({c['elev'] for c in res['cabs']}),
                boards_in_cutting_list=total, ignored=len(res['ignored'])),
                section_1_main_carcass=s1, section_2_separate_panels=s2, ignored=res['ignored'], notes=NOTES)

def to_xlsx(res, bl):
    return closet_xlsx.to_xlsx(bl, NOTES + [f"API version: {API_VERSION}"], res['ignored'])
