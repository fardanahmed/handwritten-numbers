"""Fetches 60 forms, picked at random, and the lists of right answers from NIST Special Database 19 into data/.

The archives have 348 MB and more. This reads single files out of them, about 14 MB in all."""
import io
import random
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

NIST = 'https://s3.amazonaws.com/nist-srd/SD19/'


class Remote(io.RawIOBase):
    """A file on a server that is read in pieces, so that zipfile can open it."""

    def __init__(self, url):
        self.url, self.at = url, 0
        with urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=30) as answer:
            self.size = int(answer.headers['Content-Length'])

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.at

    def seek(self, offset, whence=0):
        self.at = offset + (0, self.at, self.size)[whence]
        return self.at

    def readinto(self, buffer):
        end = min(self.at + len(buffer), self.size)
        if end <= self.at:
            return 0
        request = urllib.request.Request(self.url, headers={'Range': f'bytes={self.at}-{end - 1}'})
        with urllib.request.urlopen(request, timeout=60) as answer:
            part = answer.read()
        buffer[:len(part)] = part
        self.at += len(part)
        return len(part)


def archive(name):
    return zipfile.ZipFile(io.BufferedReader(Remote(NIST + name), 1 << 17))


def save(name, members, folder):
    folder.mkdir(parents=True, exist_ok=True)
    with archive(name) as z:
        for member in members:
            (folder / Path(member).name).write_bytes(z.read(member))


if __name__ == '__main__':
    with archive('hsf_page.zip') as z:
        forms = sorted(n for n in z.namelist() if n.endswith('.png'))
    random.seed(19)
    picked = sorted(random.sample(forms, 60))
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda i: save('hsf_page.zip', picked[i::4], Path('data/forms')), range(4)))
    # Only the first edition has the answers.
    with archive('1stEdition1995.zip') as z:
        lists = [n for n in z.namelist() if '/truerefs/' in n and n.endswith('.txt')]
    save('1stEdition1995.zip', lists, Path('data/answers'))
    print(len(picked), 'of', len(forms), 'forms,', len(lists), 'lists of answers')
