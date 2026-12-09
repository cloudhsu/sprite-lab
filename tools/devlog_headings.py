"""Series heading policy and exact, body-preserving title migration."""


def series_heading(theme, number):
    if not isinstance(number, int) or isinstance(number, bool) or number < 1:
        raise ValueError('Post number must be a positive integer')
    return f'【{theme}-{number}】'


def number_post_headings(raw, theme, number):
    bom = b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    lines = raw[len(bom):].decode('utf-8').splitlines(keepends=True)
    old, new = f'【{theme}】', series_heading(theme, number)
    if not lines or lines[0].rstrip('\r\n') not in (old, new):
        raise ValueError('Expected exact Facebook heading for this series/post')
    candidates = [i for i, line in enumerate(lines)
                  if line.rstrip('\r\n') in ('1/3 ' + old, '1/3 ' + new)]
    if len(candidates) != 1:
        raise ValueError('Expected exactly one Threads main heading')
    for i, prefix in ((0, ''), (candidates[0], '1/3 ')):
        line = lines[i]
        suffix = line[len(line.rstrip('\r\n')):]
        lines[i] = prefix + new + suffix
    return bom + ''.join(lines).encode('utf-8')
