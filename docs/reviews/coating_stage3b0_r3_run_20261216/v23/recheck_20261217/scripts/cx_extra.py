"""v2.1: is the core key set checked at all? (scope of the P301 residual on _NORMAL_NULL_RE '$')"""
from _common import T, drv, short, emit
make_receipt, classify = T.make_receipt, T.classify
emit("core_extra_finite_unknown_key", short(classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c: c.__setitem__("foo", 1.0)))))
emit("core_extra_finite_key_domain_exit_info_NL", short(classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c: c.__setitem__("domain_exit_info\n", 1.0)))))
emit("core_extra_null_key_domain_exit_info_NL", short(classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c: c.__setitem__("domain_exit_info\n", None)))))
emit("core_extra_null_key_Lambda_jn_NL", short(classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c: c.__setitem__("Lambda_jn\n", None)))))
