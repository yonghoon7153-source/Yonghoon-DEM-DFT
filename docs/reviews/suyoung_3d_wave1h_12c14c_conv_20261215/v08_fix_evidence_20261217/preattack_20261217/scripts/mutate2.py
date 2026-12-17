import json, sys
sys.path.insert(0, "/tmp/claude-0/s/185331330936/scratchpad/w1h_v08_preattack_out/scripts")
import mutate as m
m.MUT.clear()
m.MUT.update({
    "M22-pair-top-isinstance-a12-only": [("    if not (issubclass(type(a12), dict) and issubclass(type(a14), dict)):\n",
                                          "    if not (isinstance(a12, dict) and issubclass(type(a14), dict)):\n")],
    "M23-binding-top-isinstance-sealed-only": [("    if not issubclass(type(sealed_t16), dict):\n", "    if not isinstance(sealed_t16, dict):\n")],
    "M23b-binding-top-isinstance-recomputed-only": [("    if not issubclass(type(recomputed_t16), dict):\n", "    if not isinstance(recomputed_t16, dict):\n")],
    "M24-unload-arm-isinstance": [("    if not _plain_dict_w1h(arm):\n        return w1g.classify_unload_fv_status(None)\n    vu = arm.get(\"voxel_unload\")\n",
                                   "    if not isinstance(arm, dict):\n        return w1g.classify_unload_fv_status(None)\n    vu = arm.get(\"voxel_unload\")\n")],
    "M25-norm-first-seed-only": [("    r101, h1, r202, h2 = (_normalized_record_w1h(x) for x in (r101, h1, r202, h2))\n",
                                  "    r101, h1 = (_normalized_record_w1h(x) for x in (r101, h1))\n")],
    "M26-norm-skip-r101": [("    r101, h1, r202, h2 = (_normalized_record_w1h(x) for x in (r101, h1, r202, h2))\n",
                            "    h1, r202, h2 = (_normalized_record_w1h(x) for x in (h1, r202, h2))\n")],
    "M26b-norm-skip-r202": [("    r101, h1, r202, h2 = (_normalized_record_w1h(x) for x in (r101, h1, r202, h2))\n",
                             "    r101, h1, h2 = (_normalized_record_w1h(x) for x in (r101, h1, h2))\n")],
    "M27-norm-lists-not-looked-into": [("        if t is dict or t is list or t is tuple:\n            xid = id(x)\n",
                                        "        if t is dict or t is tuple:\n            xid = id(x)\n")],
    "M28-norm-tuples-not-looked-into": [("        if t is dict or t is list or t is tuple:\n            xid = id(x)\n",
                                         "        if t is dict or t is list:\n            xid = id(x)\n")],
    "M29-norm-recomputed-only-in-binding": [("    sealed_t16, recomputed_t16 = _normalized_record_w1h(sealed_t16), _normalized_record_w1h(recomputed_t16)\n",
                                             "    recomputed_t16 = _normalized_record_w1h(recomputed_t16)\n")],
    "M30-unload-net-word-missing": [("                unload[k] = _UNLOAD_FV_UNKNOWN_W1H\n", "                unload[k] = \"UNLOAD_FV_MISSING_REPORT_ONLY\"\n")],
    "M31-unload-net-wrong-binding": [("                    seeds[seed_tag] = _pair_failure_record_w1h(seed_tag, n12, n14, type(exc).__name__, rb.get(n12))\n                    failed.add(seed_tag)\n",
                                      "                    seeds[seed_tag] = _pair_failure_record_w1h(seed_tag, n12, n14, type(exc).__name__, None)\n                    failed.add(seed_tag)\n")],
    "M32-unload-before-pairs-not-moved": [("    for seed_tag in seeds:\n        tech_all += seeds[seed_tag][\"tech_reasons\"]\n",
                                           "    for seed_tag in sorted(seeds, reverse=True):\n        tech_all += seeds[seed_tag][\"tech_reasons\"]\n")],
    "M33-unload-refused-as-ok-word": [("        return w1g.classify_unload_fv_status({})\n    return w1g.classify_unload_fv_status(None)\n",
                                       "        return w1g.classify_unload_fv_status({\"fv_converged\": True, \"se_percolating\": True})\n    return w1g.classify_unload_fv_status(None)\n")],
})
for mid in list(m.MUT):
    print(json.dumps(m.run(mid), sort_keys=True), flush=True)
