"""pmm_patp — self-contained PMM/PATP estimator package for the
PMM-SDR code supplement (vendored from the sdr-kunchenko research repo).

Pure-Python modules (no R required): basis, fractional, dispatch_ext,
inference, pooled, cumulants, heavy_tail. The optional `oracle` module bridges
to the R package EstemPMM via rpy2 for the PMM2/PMM3 comparison columns.
"""
__all__ = [
    "basis", "fractional", "dispatch_ext", "inference",
    "pooled", "cumulants", "heavy_tail",
]
