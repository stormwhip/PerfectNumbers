"""Run the scoped cold suites for this research increment (stdlib by default).

Longer exact arithmetic is opt-in with --extended. This does not replay all
historical shard proofs or rerun the inherited 1/8 capacity computation.
"""
import argparse
from pathlib import Path
import subprocess
import sys
from time import monotonic

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREFIX = 'Research/Dec04Frontier2400/'
CORE = [
    (PREFIX+'CheckBaseline.py',),
    ('Research/CHGN2400/Verify.py',),
    ('Research/CHGN2400/TestVerify.py',),
    ('Research/CHGN2400/EulerPilot/VerifyEuler.py',),
    ('Research/CHGN2400/EulerPilot/AuditNovelty.py',),
    ('Research/CHGN2400/EulerPilot/TestEuler.py',),
    ('Research/CHGN2400/Followup/VerifySparse.py',),
    ('Research/CHGN2400/Followup/TestRepeated.py',),
    ('Research/CHGN2400/Repeated612/VerifyLadder.py',),
    ('Research/CHGN2400/Repeated612/VerifyPaydown.py',),
    ('Research/CHGN2400/Repeated612/TestLadder.py',),
    ('Research/CHGN2400/HighEuler13/Verify.py',),
    ('Research/CHGN2400/Neighbor208/Replay.py',),
    ('Research/CHGN2400/Neighbor208/Test.py',),
    ('Research/CHGN2400/Neighbor204/Replay.py','204'),
    ('Research/CHGN2400/Neighbor204/Replay.py','198'),
    ('Research/CHGN2400/Neighbor204/Test.py',),
    ('Research/CHGN2400/Neighbor204/Inventory.py',),
    ('Research/CHGN2400/Neighbor196/Replay.py','196'),
    ('Research/CHGN2400/Neighbor196/Replay.py','192'),
    ('Research/CHGN2400/Neighbor196/Test.py',),
    ('Research/CHGN2400/Neighbor196/Compare.py',),
    ('Research/CHGN2400/Neighbor190/Replay.py',),
    ('Research/CHGN2400/Neighbor190/Test.py',),
    ('Research/CHGN2400/Neighbor186/Replay.py','186'),
    ('Research/CHGN2400/Neighbor186/Test.py','186'),
    ('Research/CHGN2400/Neighbor186/Replay.py','184'),
    ('Research/CHGN2400/Neighbor186/Test.py','184'),
    ('Research/CHGN2400/NeighborScreen/Partial174.py',),
    ('Research/CHGN2400/Neighbor182Study/Nonlinear182.py',),
    ('Research/CHGN2400/Neighbor182Study/PriceGap.py',),
    ('Research/CHGN2400/Neighbor182Study/Rectangle.py',),
    ('Research/CHGN2400/AlternateQ10/Replay.py',),
    ('Research/CHGN2400/AlternateQ10/Inventory.py',),
    ('Research/CHGN2400/AlternateMore/Replay.py','214','276'),
    ('Research/CHGN2400/AlternateMore/Inventory.py',),
    ('Research/CHGN2400/AlternateParity/Replay.py','270','268','266'),
    ('Research/CHGN2400/Phi7/Replay.py',),
    ('Research/CHGN2400/Phi7/Inventory.py',),
    ('Research/CHGN2400/ExteriorFactors/Replay.py',),
    ('Research/CHGN2400/ExteriorReuse/Replay.py','228'),
    ('Research/CHGN2400/F12Roof/Replay.py','210'),
    ('Research/CHGN2400/F12Roof/Test.py',),
    ('Research/CHGN2400/F12Roof208/Replay.py',),
    (PREFIX+'Tests.py',),
    (PREFIX+'Root1304/Replay.py',),
    (PREFIX+'Root1304/F150/Replay.py',),
    (PREFIX+'Root1304/F150/MidChildren/Check.py',),  # also replays the LowChildren and stock packets
    (PREFIX+'Root1304/NextEven/Check.py',),
    (PREFIX+'Root1304/NextEven/Tests.py',),
    (PREFIX+'Root1304/NextEven/ResidualA6Z1K4/Check.py',),
    (PREFIX+'Root1304/NextEven/ResidualA6Z1K4/Tests.py',),
    (PREFIX+'Root1304/NextEven/FinalResidual/Tests.py',),
    (PREFIX+'Root1304/F162/Check.py',),
    (PREFIX+'Root1304/F162/Tests.py',),
    (PREFIX+'Root1304/F162/Trailing10/Tests.py',),
    (PREFIX+'Root1304/F138/Tests.py',),
    (PREFIX+'Root1304/F136/Check.py',),
    (PREFIX+'Root1304/F136/Tests.py',),
    (PREFIX+'Root1304/F136/Trailing10/Check.py',),
    (PREFIX+'Root1304/F136/Trailing10/Tests.py',),
    (PREFIX+'Scope31H192/Replay.py',),
    (PREFIX+'Scope31H192/Tests.py',),
    (PREFIX+'Scope31H192Owners/Replay.py',),
    (PREFIX+'Scope31H192Owners/Tests.py',),
    (PREFIX+'Scope31H192Chains/Replay.py',),
    (PREFIX+'Scope31H192Chains/Tests.py',),
    (PREFIX+'Root1304/F168/SecondPivot/Tests.py',),
    (PREFIX+'Euler36225/Replay.py',),
    (PREFIX+'Euler36217/Replay.py',),
    (PREFIX+'Euler36213/Replay.py',),
    (PREFIX+'Euler36201/Replay.py',),
    (PREFIX+'Euler36201/Hard457.py',),
    (PREFIX+'Euler36201/GuardedJoint457.py',),
    (PREFIX+'Euler36201/TestGuarded.py',),
    (PREFIX+'Euler36193/Replay.py',),
    (PREFIX+'Root1902/Run.py',),
    (PREFIX+'Root1904/Replay.py',),
    (PREFIX+'Root1906/Run.py',),
    (PREFIX+'Root1908/Run.py',),
    (PREFIX+'Root1910/Run.py',),
    (PREFIX+'Root1912/Run.py',),
    (PREFIX+'Root1914/Run.py',),
    (PREFIX+'Root1920/Replay.py',),
    (PREFIX+'Root1932/Run.py',),
    (PREFIX+'Root1948/Replay.py',),
    (PREFIX+'Root710/VerifyFibers.py',),
    (PREFIX+'Seven12Cells/Replay.py',),
    (PREFIX+'Root724/Replay.py',),
    (PREFIX+'Root724/Tests.py',),
    (PREFIX+'Root724/Novel/Check.py','--compare'),
    (PREFIX+'Root724/Novel/Tests.py',),
    (PREFIX+'Root724/Residual/Check.py',),
    (PREFIX+'Root724/Residual/Tests.py',),
    (PREFIX+'Root724/Deep72/Check.py',),
    (PREFIX+'Root724/Deep72/Tests.py',),
    (PREFIX+'Root724/Union.py',),
    (PREFIX+'Root724/Deep66/Check.py',),
    (PREFIX+'Root724/Deep66/Tests.py',),
    (PREFIX+'Root724/Deep66Further/Check.py',),
    (PREFIX+'Root724/Deep66Further/Tests.py',),
    (PREFIX+'Root724/Deep66E6/Check.py',),
    (PREFIX+'Root724/Deep66E6/Tests.py',),
    (PREFIX+'Root724/Deep66E4/Check.py',),
    (PREFIX+'Root724/Deep66E4/Tests.py',),
    (PREFIX+'Root724/Deep66E4K18/Check.py',),
    (PREFIX+'Root724/Deep66E4K18/Tests.py',),
    (PREFIX+'LowKeys/Replay.py',),
    (PREFIX+'LowKeys/Weighted718/Check.py',),
    ('Research/SharedLemmas2400/Tests.py',),
    ('Research/ProofDag2400/TestExactDag.py',),
]
EXTENDED = [
    (PREFIX+'Root1916/Replay.py',),
    (PREFIX+'Root1930/Replay.py',),
    (PREFIX+'Root1930/F2H10/Check.py',),
    (PREFIX+'Root1930/F2H6/Check.py',),
    (PREFIX+'Root1930/F2H4/Check.py',),
    (PREFIX+'Root1930/F2H2/Check.py',),
    (PREFIX+'Root1930/F2H1/Check.py',),
    (PREFIX+'Rough13x618.py',),
    (PREFIX+'HighBlocks/VerifyJoint.py',),
    (PREFIX+'HighBlocks/CompareReserve.py',),
    (PREFIX+'HighBlocks/VerifyMixedReserve.py',),
    (PREFIX+'HighBlocks/InternalFifth/Verify.py',),
    (PREFIX+'HighBlocks/InternalLinear/Verify.py',),
    (PREFIX+'HighBlocks/ExteriorLinear/Verify.py',),
    (PREFIX+'HighBlocks/ExteriorLinear2/Verify.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Verify.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Tail.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/PureTail.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/PureExtension.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Cofactor.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/PureAnalytic.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Band40.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Band40Count.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Band30.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Band30Count.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Band20.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/ResidueAbundance.py','--count'),
    (PREFIX+'HighBlocks/ExteriorLinear3/ResidueClosure5.py','--count'),
    (PREFIX+'HighBlocks/ExteriorLinear3/HeightSix.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Band18.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Band16.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Band14.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Band12.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Band10.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Mixed31.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Mixed31Below.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/Euler31.py',),
    ('Research/ProofDag2400/TestExportExact.py',),
    (PREFIX+'HighBlocks/ExteriorLinear3/CofactorPrice4.py','--prefix','997','--large'),
    (PREFIX+'LinearWide/Test.py',),
    (PREFIX+'NearOrigin31.py',PREFIX+'NearOrigin31.json.gz'),
    (PREFIX+'NearOriginForest.py',),
    (PREFIX+'NearOriginMultiplicity.py',),
    (PREFIX+'NearOriginAbundance.py',),
    (PREFIX+'FifthCensus.py',),
    ('Research/ExactPricing2400/NearPilot/Replay.py',),
    ('Research/ExactPricing2400/NearPilot/Independent.py',),
    ('Research/ExactPricing2400/NearPilot/Test.py',),
    ('Research/ExactPricing2400/OuterBand/Test.py',),
    ('Research/ExactPricing2400/OuterBand/CompareHistory.py',),
    ('Research/ExactPricing2400/OuterPositive/Test.py',),
    ('Research/ExactPricing2400/OuterPositive/Verify.py','--dual-tail'),
    ('Research/ExactPricing2400/LinearPilot/TestOddCompletion.py',),
    ('Research/ExactPricing2400/LinearPilot/FactorTile.py',),
    ('Research/ExactPricing2400/LinearPilot/OddCompletion.py','--exponent','575','--budget','75','--compare','Research/ExactPricing2400/LinearPilot/Budget75Q575.json'),
    # Superseded A-only endpoint receipts are not replayed as proofs here.
    ('Research/ExactPricing2400/LinearPilot/TestMedium.py',),
    ('Research/ExactPricing2400/LinearPilot/TestSatellite.py',),
    ('Research/ExactPricing2400/LinearPilot/TestOwnerEnvelope.py',),
    ('Research/ExactPricing2400/LinearPilot/DeepMediumCutoff.py','--exponent','565','--budget','100',
     '--compare','Research/ExactPricing2400/LinearPilot/Budget100Q565Medium.json'),
    ('Research/ExactPricing2400/LinearPilot/SatelliteCutoff.py','--budget','112','--exponent','559',
     '--hints','Research/ExactPricing2400/LinearPilot/DeepSatelliteFactors.json',
     '--compare','Research/ExactPricing2400/LinearPilot/Budget112Q559SatelliteCorrected.json'),
    ('Research/ExactPricing2400/LinearPilot/Grid.py','--exponent','559','--compare','Research/ExactPricing2400/LinearPilot/GridQ559.json'),
    (PREFIX+'LinearWide/Union.py','--short','559'),
    ('Research/ExactPricing2400/LinearPilot/SatelliteCutoff.py','--budget','128','--exponent','550',
     '--hints','Research/ExactPricing2400/LinearPilot/DeepSatelliteFactors.json',
     '--hints','Research/ExactPricing2400/LinearPilot/FinalSatelliteFactors.json',
     '--compare','Research/ExactPricing2400/LinearPilot/Budget128Q550SatelliteCorrected.json'),
    ('Research/ExactPricing2400/LinearPilot/Grid.py','--exponent','550','--compare','Research/ExactPricing2400/LinearPilot/GridQ550.json'),
    (PREFIX+'LinearWide/DirectProjection.py',),
    (PREFIX+'LinearWide/LowerShort.py',),
    (PREFIX+'LinearWide/TestLower.py',),
    *((PREFIX+'LinearWide/LowerBands.py','--band',str(k)) for k in range(1,4)),
    (PREFIX+'LinearWide/Union.py','--short','550'),
    ('Research/ExactPricing2400/LinearPilot/SatelliteCutoff.py','--budget','132','--exponent','546',
     '--hints','Research/ExactPricing2400/LinearPilot/DeepSatelliteFactors.json',
     '--hints','Research/ExactPricing2400/LinearPilot/FinalSatelliteFactors.json',
     '--compare','Research/ExactPricing2400/LinearPilot/Budget132Q546SatelliteCorrected.json'),
    (PREFIX+'LinearWide/Projected546.py','--through','250000'),
    ('Research/ExactPricing2400/LinearPilot/Fractional546.py','--self-test'),
    ('Research/ExactPricing2400/LinearPilot/Fractional546.py','--compare',
     'Research/ExactPricing2400/LinearPilot/Budget132Q24e544Fractional.json'),
    (PREFIX+'LinearWide/ProjectedFractional.py',),
    ('Research/ExactPricing2400/LinearPilot/PowerResidueJoin.py',),
    ('Research/ExactPricing2400/LinearPilot/PowerCutoff544.py','--compare',
     'Research/ExactPricing2400/LinearPilot/Budget136Q544Power.json'),
    (PREFIX+'LinearWide/Projected544.py',),
    ('Research/ExactPricing2400/LinearPilot/PowerCutoff542.py','--compare',
     'Research/ExactPricing2400/LinearPilot/Budget142Q542Power.json'),
    (PREFIX+'LinearWide/Projected542.py',),
    ('Research/ExactPricing2400/LinearPilot/PowerCutoff540.py','--self-test'),
    ('Research/ExactPricing2400/LinearPilot/PowerCutoff540.py','--compare',
     'Research/ExactPricing2400/LinearPilot/Budget144Q540Power.json'),
    (PREFIX+'LinearWide/Projected540.py',),
    ('Research/ExactPricing2400/LinearPilot/Delta540.py','--self-test'),
    ('Research/ExactPricing2400/LinearPilot/Delta540.py','--factor','1','--budget','145','--compare',
     'Research/ExactPricing2400/LinearPilot/Budget145Q539Delta.json'),
    (PREFIX+'LinearWide/Projected539.py',),
    ('Research/ExactPricing2400/LinearPilot/Delta539.py','--self-test'),
    ('Research/ExactPricing2400/LinearPilot/Delta539.py','--compare',
     'Research/ExactPricing2400/LinearPilot/Budget146Q538Delta.json'),
    (PREFIX+'LinearWide/Projected538.py',),
    ('Research/ExactPricing2400/TestCore.py',),
    ('Research/ExactPricing2400/Verify.py',),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--extended',action='store_true')
    ap.add_argument('--outer-band',action='store_true',help='also replay all 18 complete exterior origin bands (long)')
    ap.add_argument('--linear-wide',action='store_true',help='replay the 14 bands justified by uniform-block cutoffs (long)')
    ap.add_argument('--lower-euler-cap',type=Path,metavar='CPP_JOIN',
                    help='also replay the intermediate 5*10^574 cutoff using the source-built C++ join (long)')
    ap.add_argument('--compose-euler36',action='store_true',help='compose the h102/h108 conditional Euler-exponent cap (long)')
    ap.add_argument('--verbose',action='store_true',help='include full JSON receipts in the output')
    args = ap.parse_args()
    programs = CORE + (EXTENDED if args.extended else [])
    if args.outer_band:
        programs += [('Research/ExactPricing2400/OuterBand/VerifyBand.py','--complete')]
    if args.linear_wide:
        programs += [(PREFIX+'LinearWide/Replay.py','--band',str(k)) for k in range(1,15)]
    if args.compose_euler36:
        programs += [(PREFIX+'Euler36169/ComposeCap.py','--full'),
                     (PREFIX+'Euler36165Scout/Census.py',),
                     (PREFIX+'Euler36165Scout/GuardedQ5.py',)]
    if args.lower_euler_cap:
        programs += [('Research/ExactPricing2400/LinearPilot/OddCompletion.py','--fast',str(args.lower_euler_cap.resolve(strict=True)),
                      '--factor','5','--exponent','574','--budget','75',
                      '--compare','Research/ExactPricing2400/LinearPilot/Budget75Q5e574.json')]
    clock = monotonic()
    for program in programs:
        start = monotonic()
        print('START', program[0], flush=True)
        p = subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',*program],
                           cwd=ROOT, text=True, stdout=None if args.verbose else subprocess.PIPE,
                           check=False)
        if p.returncode:
            if p.stdout:
                print(p.stdout, file=sys.stderr)
            raise SystemExit(f'FAIL {program[0]} (exit {p.returncode})')
        print(f'PASS {program[0]} {monotonic()-start:.3f}s', flush=True)
    print(f'PASS {len(programs)} cold suites in {monotonic()-clock:.3f}s')


if __name__ == '__main__':
    main()
