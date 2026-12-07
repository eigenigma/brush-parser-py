use std::fmt;

/// Translates UTF-8 byte offsets of one text into char indices. Holds one
/// entry per multi-byte char, so ASCII text holds none.
pub struct CharOffsets {
    multibyte: Vec<MultiByteChar>,
}

struct MultiByteChar {
    start: usize,
    /// Bytes beyond one per char, summed over every char up to and including
    /// this one.
    extra_bytes: usize,
}

/// A byte offset beyond the text or inside a multi-byte char.
#[derive(Debug, PartialEq, Eq)]
pub struct InvalidOffset {
    byte_offset: usize,
    text_len: usize,
}

impl fmt::Display for InvalidOffset {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(
            formatter,
            "byte offset {} is not a char boundary of the {}-byte text",
            self.byte_offset, self.text_len
        )
    }
}

impl CharOffsets {
    pub fn new(text: &str) -> Self {
        let multibyte = text
            .char_indices()
            .filter(|(_, ch)| ch.len_utf8() > 1)
            .scan(0, |extra_bytes, (start, ch)| {
                *extra_bytes += ch.len_utf8() - 1;
                Some(MultiByteChar {
                    start,
                    extra_bytes: *extra_bytes,
                })
            })
            .collect();
        Self { multibyte }
    }

    /// `text` is the text this index was built from. The end of the text is a
    /// valid offset and maps to the char count.
    pub fn char_index(&self, text: &str, byte_offset: usize) -> Result<usize, InvalidOffset> {
        if !text.is_char_boundary(byte_offset) {
            return Err(InvalidOffset {
                byte_offset,
                text_len: text.len(),
            });
        }
        let preceding = self.multibyte.partition_point(|ch| ch.start < byte_offset);
        let extra_bytes = self
            .multibyte
            .get(..preceding)
            .and_then(<[_]>::last)
            .map_or(0, |ch| ch.extra_bytes);
        Ok(byte_offset - extra_bytes)
    }
}

#[cfg(test)]
mod tests {
    use super::{CharOffsets, InvalidOffset};

    /// Chars of 1, 2, 3, 4 and 1 bytes, starting at bytes 0, 1, 3, 6 and 10;
    /// the text ends at byte 11.
    const MIXED: &str = "a\u{e9}\u{65e5}\u{1f600}b";

    fn char_index(text: &str, byte_offset: usize) -> Result<usize, InvalidOffset> {
        CharOffsets::new(text).char_index(text, byte_offset)
    }

    #[test]
    fn ascii_offsets_are_char_indices() {
        for offset in 0..=3 {
            assert_eq!(char_index("abc", offset), Ok(offset));
        }
    }

    #[test]
    fn offsets_on_char_boundaries_count_preceding_chars() {
        for (byte_offset, expected) in [(0, 0), (1, 1), (3, 2), (6, 3), (10, 4)] {
            assert_eq!(char_index(MIXED, byte_offset), Ok(expected));
        }
    }

    #[test]
    fn end_of_text_maps_to_char_count() {
        assert_eq!(char_index(MIXED, MIXED.len()), Ok(MIXED.chars().count()));
        assert_eq!(char_index("", 0), Ok(0));
    }

    #[test]
    fn offset_inside_multibyte_char_is_invalid() {
        for byte_offset in [2, 4, 5, 7, 8, 9] {
            assert_eq!(
                char_index(MIXED, byte_offset),
                Err(InvalidOffset {
                    byte_offset,
                    text_len: 11
                })
            );
        }
    }

    #[test]
    fn offset_beyond_text_is_invalid() {
        assert_eq!(
            char_index("abc", 4),
            Err(InvalidOffset {
                byte_offset: 4,
                text_len: 3
            })
        );
        assert_eq!(
            char_index(MIXED, 12),
            Err(InvalidOffset {
                byte_offset: 12,
                text_len: 11
            })
        );
    }
}
