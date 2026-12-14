"""Run matching before/after reviews for one school or all eight schools."""
import sys
import fire_review as review

SCHOOLS = {
    'ICE': ('bang','FROST FROSTLANCE PERMAFROST GLACIER_BREAK'),
    'STORM': ('loi','Q DRAGON THUNDERCLAP STORM_CAGE THUNDER_ROOT PLASMA_RIFT'),
    'WATER': ('thuy','TIDAL KRAKEN LEVIATHAN VOID_TORRENT STEAM_DRAGON'),
    'WIND': ('phong','TEMPEST GALE_REAPERS'),
    'EARTH': ('tho','QUAKE GROUNDBREAK STONE_TITAN GLACIER_BREAK'),
    'LIGHT': ('quang','LOTUS HOLYSMITE SOLAR_FLARE ECLIPSE_DIVE PRISM_CATASTROPHE'),
    'DARK': ('am','R GRAVITY CHAINS ECLIPSE SHADOWRIFT UMBRAL_GRASP ECLIPSE_DIVE VOID_TORRENT'),
}
ALL_SCHOOLS=('FIRE',*SCHOOLS)
FIRE_KEYS=tuple(review.KEYS)
FIRE_TITLE, FIRE_OUT, FIRE_CACHE=review.TITLE, review.OUT, review.CACHE


def select(school):
    name, others = SCHOOLS[school]
    review.KEYS = [f'{school}_{i:02}' for i in range(1,28)]+others.split()
    review.TITLE = review.tr.room_book.SCHOOLS[school][0].upper()
    review.OUT = review.ROOT/'review/vfx'/name
    review.CACHE = review.ROOT/'review/original'/name


def run_school(mode,school):
    school=school.upper()
    if school=='FIRE':
        review.KEYS=list(FIRE_KEYS)
        review.TITLE,review.OUT,review.CACHE=FIRE_TITLE,FIRE_OUT,FIRE_CACHE
        keys=review.KEYS
    else:
        select(school)
        keys=review.KEYS
    review.run(mode,keys)
    if mode=='after':
        review.board()


def run_all(mode):
    """Run the same review mode for fire and the seven other schools."""
    for school in ALL_SCHOOLS:
        run_school(mode,school)


if __name__=='__main__':
    if len(sys.argv)<2:
        raise SystemExit('Usage: python tools/school_review.py before|after [ALL|FIRE|ICE|STORM|WATER|WIND|EARTH|LIGHT|DARK]')
    mode=sys.argv[1]
    requested=tuple(school.upper() for school in sys.argv[2:])
    if not requested or requested==('ALL',):
        run_all(mode)
    else:
        for school in requested:
            run_school(mode,school)
