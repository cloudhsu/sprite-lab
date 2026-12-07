"""Independent source-over oracle for explicitly introduced diagnostic support."""
import numpy as np
from PIL import Image


def source_over_formula(layers):
    shape = np.asarray(layers[0]).shape
    alpha = np.zeros(shape[:2], dtype=float)
    premultiplied = np.zeros(shape[:2]+(3,), dtype=float)
    for layer in layers:
        array = np.asarray(layer).astype(float)/255
        top = array[:, :, 3]
        premultiplied = array[:, :, :3]*top[:, :, None]+premultiplied*(1-top[:, :, None])
        alpha = top+alpha*(1-top)
    rgb = np.divide(premultiplied, alpha[:, :, None], out=np.zeros_like(premultiplied), where=alpha[:, :, None]>0)
    return np.floor(np.clip(np.dstack((rgb, alpha)), 0, 1)*255+.5).astype("uint8")


def max_visible_error(actual, expected):
    actual = np.asarray(actual).astype(int); expected = expected.astype(int)
    visible = (actual[:, :, 3]>0) | (expected[:, :, 3]>0)
    alpha_error = np.max(np.abs(actual[:, :, 3]-expected[:, :, 3]))
    rgb_error = np.max(np.abs(actual[:, :, :3]-expected[:, :, :3])[visible]) if visible.any() else 0
    return int(max(alpha_error, rgb_error))


def make_control(split_rgba, visible_changed_pixels, reference, observed_core, line_mask):
    original = np.array(reference.convert("RGBA"))
    core = (np.asarray(observed_core)==255) & (original[:, :, 3]>0)
    mask = Image.fromarray((core*255).astype("uint8"))
    back, front = split_rgba(reference, mask)
    pixels = core & (np.asarray(line_mask)==255)
    support = np.zeros_like(original); support[pixels] = [255, 0, 255, 255]
    support = Image.fromarray(support)
    correct = Image.alpha_composite(Image.alpha_composite(back, support), front)
    mutant = Image.alpha_composite(Image.alpha_composite(back, front), support)
    positive_error = max_visible_error(correct, source_over_formula([back, support, front]))
    mutant_error = max_visible_error(mutant, source_over_formula([back, front, support]))
    actual_mutation = visible_changed_pixels(correct, mutant)
    empty1 = Image.alpha_composite(back, front); empty2 = Image.alpha_composite(front, back)
    passed = pixels.any() and actual_mutation.any() and not (actual_mutation & ~pixels).any() and positive_error<=1 and mutant_error<=1
    report = {"actual_overlap_pixels": int(pixels.sum()), "actual_mutant_difference_pixels": int(actual_mutation.sum()),
        "differences_outside_introduced_support": int((actual_mutation & ~pixels).sum()),
        "positive_independent_formula_max_LSB_error": positive_error, "mutant_independent_formula_max_LSB_error": mutant_error,
        "predeclared_formula_error_bound_LSB": 1, "correct_RGBA_equal": np.array_equal(np.asarray(correct), original),
        "positive_visible_change_vs_original_pixels": int(visible_changed_pixels(correct, reference).sum()),
        "positive_original_difference_interpretation": "Expected source-over through unchanged semitransparent finger core, not raw art correction or recovered hidden hilt",
        "source_alpha_modified": False, "empty_order_equal": not visible_changed_pixels(empty1, empty2).any(),
        "empty_raw_RGBA_equal": np.array_equal(np.asarray(empty1), np.asarray(empty2)), "empty_overlap_verdict": "INSENSITIVE_NO_OVERLAP",
        "positive_control_verdict": "PASS_COMPOSITOR_ONLY" if passed else "FAIL_OR_INSENSITIVE"}
    return report, {"correct": correct, "wrong-order": mutant, "empty-overlap": empty1, "known-support": support,
                    "front-core": front, "back": back, "opaque-core-mask": mask}
