# Scoped assisted f18:g6 nested patch

The [bounded patch](SixNestedBoundedPacket.json), independently replayed with the frozen [Round10 packet](../Round10/EighteenSixBoundedPacket.json), raises cold whole-third coverage under pivot `129641` from 92/100 to **94/100**. The [receipt](SixNestedBoundedReceipt.json) authenticates 69 new strict forest leaves and their exact ancestry; it closes whole third heights **22 and 30**. Nothing is claimed on the separate unsplit third heights `2,46,60,72`.

| New complete nested branch | Forced fifth pivot | Exact heights; strict bare tail |
|---|---|---|
| `22/2` | `6054260844084886658520283` | `{2,4,6,10,12,14,16,18,20,22,24}`; 51 |
| `30/10` | `52792388972610208378264237` | `{1,2,4,5,6,9,10,12,13,14,16,18,20}`; 41 |
| `30/12` | `13803295099725890548091993029` | `{1,2,4,6,8,9,10,12,13,14,16}`; 36 |
| `30/16` | `1791581818354711282057442717664774989155514916127160477922950568918914150021987321871381973917906352901489286825037256614427237490830826397631113382710749331086577` | `{1,2}`; 7 |
| `36/10` | `48107061210022849` | `{1,4,6,9,10,12,13,16,18,21,22,24}`; 49 |
| `6/6` | `110027693452354272284053614778435883953256017631320670327922697549184796429313011710297227` | `{2,4,6}`; 16 |

The narrow `22/2` split needed one targeted witness-ECM follow-up: the remaining fifth height 4 moved from 2342 to 2402. `30/12` is based on the stronger compulsory ECM campaign in [stage receipt](SixNestedStage.json); its alternate p−1 pivot was not used. The analogous `36/6` stage returned no divisor, and same-forest witness enrichment plateaued. `6/22` independently crossed at 2400 strict after the last witness batch. Four omitted but previously found strict high `h6` forests were revalidated through the patch.

**Scoped open paths:** `6/10`, `6/12`, `6/16` under fourth pivot `1792027833325577`, and `36/6` under fourth pivot `7530037231623583321`. This is not whole-second coverage. The following replay joins only the selected bounded patch (not earlier snapshots), with no reliance on raw discovery floors:

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery/Round11'
python -I -S -B "$d/SixNestedReplay.py" "$d/SixNestedBoundedPacket.json"
```
