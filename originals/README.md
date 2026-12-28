# originals

The untouched photo files. None of this is committed: the files still carry
their EXIF data, including the date and possibly the place they were taken.

    originals/
      <oil or place>/     matched photos, named for what they show:
        front.heic          front.heic, back.heic, box.heic, ...
        back.heic
      shelf/              photos of the whole collection, named by date
      unsorted/           not matched to anything yet
        2026-04-15/         one folder per day, camera file names
        undated/            photos with no date in them

A folder under `originals/` has the same name as the page in `_oils/` or
`_places/` and as the folder of web copies in `assets/photos/`.

`scripts/add_photo.py` moves a photo from `unsorted/` to its oil and writes
the web copy. Whatever is left in `unsorted/` has not been used.
