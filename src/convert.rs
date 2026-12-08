use std::cell::OnceCell;
use std::sync::Arc;

use pyo3::exceptions::PyRuntimeError;
use pyo3::prelude::*;

use crate::offsets::CharOffsets;

/// What one entry point hands to every conversion: the Python token and the
/// text it received, which the byte offsets reported by upstream index.
pub struct Conversion<'py, 'text> {
    py: Python<'py>,
    text: &'text str,
    offsets: OnceCell<CharOffsets>,
}

impl<'py, 'text> Conversion<'py, 'text> {
    pub fn new(py: Python<'py>, text: &'text str) -> Self {
        Self {
            py,
            text,
            offsets: OnceCell::new(),
        }
    }

    pub fn py(&self) -> Python<'py> {
        self.py
    }

    /// Char index of the char starting at `byte_offset`; the end of the text
    /// maps to the char count. An offset beyond the text or inside a
    /// multi-byte char raises `RuntimeError`.
    pub fn char_index(&self, byte_offset: usize) -> PyResult<usize> {
        self.offsets
            .get_or_init(|| CharOffsets::new(self.text))
            .char_index(self.text, byte_offset)
            .map_err(|invalid| {
                PyRuntimeError::new_err(format!(
                    "brush-parser reported an invalid offset: {invalid}"
                ))
            })
    }
}

pub trait FromRust<T>: Sized {
    fn from_rust(cx: &Conversion<'_, '_>, value: &T) -> PyResult<Self>;
}

macro_rules! identity_from_rust {
    ($($ty:ty),+ $(,)?) => {
        $(
            impl FromRust<$ty> for $ty {
                fn from_rust(_cx: &Conversion<'_, '_>, value: &$ty) -> PyResult<Self> {
                    Ok(value.clone())
                }
            }
        )+
    };
}

identity_from_rust!(String, bool, char, i32, i64, u32, usize);

impl<T, U: FromRust<T>> FromRust<Option<T>> for Option<U> {
    fn from_rust(cx: &Conversion<'_, '_>, value: &Option<T>) -> PyResult<Self> {
        value
            .as_ref()
            .map(|inner| U::from_rust(cx, inner))
            .transpose()
    }
}

impl<T, U: FromRust<T>> FromRust<Box<T>> for U {
    fn from_rust(cx: &Conversion<'_, '_>, value: &Box<T>) -> PyResult<Self> {
        U::from_rust(cx, value)
    }
}

impl<T, U: FromRust<T>> FromRust<Arc<T>> for U {
    fn from_rust(cx: &Conversion<'_, '_>, value: &Arc<T>) -> PyResult<Self> {
        U::from_rust(cx, value)
    }
}

/// Implements [`FromRust`] for a struct node by converting each listed
/// source expression into the matching field. The `|cx, value|` form names
/// the conversion context, for a source expression that needs it.
macro_rules! from_rust_struct {
    (
        $rust:ty => $node:ident, $value:ident { $( $field:ident : $source:expr ),+ $(,)? }
    ) => {
        $crate::convert::from_rust_struct!($rust => $node, |cx, $value| {
            $( $field: $source ),+
        });
    };
    (
        $rust:ty => $node:ident,
        |$cx:ident, $value:ident| { $( $field:ident : $source:expr ),+ $(,)? }
    ) => {
        impl $crate::convert::FromRust<$rust> for ::pyo3::Py<$node> {
            fn from_rust(
                $cx: &$crate::convert::Conversion<'_, '_>,
                $value: &$rust,
            ) -> ::pyo3::PyResult<Self> {
                ::pyo3::Py::new(
                    $cx.py(),
                    $node { $( $field: $crate::convert::FromRust::from_rust($cx, &$source)? ),+ },
                )
            }
        }
    };
}

/// Implements [`FromRust`] for a unit enum by mapping variants by name.
macro_rules! from_rust_unit_enum {
    ($module:ident :: $rust:ident => $node:ident { $($variant:ident),+ $(,)? }) => {
        impl $crate::convert::FromRust<$module::$rust> for ::pyo3::Py<$node> {
            fn from_rust(
                cx: &$crate::convert::Conversion<'_, '_>,
                value: &$module::$rust,
            ) -> ::pyo3::PyResult<Self> {
                let node = match value {
                    $( $module::$rust::$variant => $node::$variant, )+
                };
                ::pyo3::Py::new(cx.py(), node)
            }
        }
    };
}

/// Maps each upstream variant by name, using the Python field names for
/// tuple variants and the upstream field names for named variants.
macro_rules! from_rust_enum {
    ($rust:path => $node:ident {
        $( $variant:ident $(($($tuple:ident),+ $(,)?))? $({$($named:ident),+ $(,)?})? ),+
        $(,)?
    }) => {
        impl $crate::convert::FromRust<$rust> for ::pyo3::Py<$node> {
            fn from_rust(
                cx: &$crate::convert::Conversion<'_, '_>,
                value: &$rust,
            ) -> ::pyo3::PyResult<Self> {
                use $rust as Upstream;
                let node = match value {
                    $( Upstream::$variant $(($($tuple),+))? $({$($named),+})? => $node::$variant {
                        $($($tuple: $crate::convert::FromRust::from_rust(cx, $tuple)?),+)?
                        $($($named: $crate::convert::FromRust::from_rust(cx, $named)?),+)?
                    }, )+
                };
                $crate::convert::enum_node(cx.py(), node)
            }
        }
    };
}

/// A complex-enum value lands on its variant subclass only through
/// `IntoPyObject`, not through `Py::new`.
pub fn enum_node<'py, E>(py: Python<'py>, node: E) -> PyResult<Py<E>>
where
    E: IntoPyObject<'py, Target = E, Output = Bound<'py, E>, Error = PyErr>,
{
    Ok(node.into_pyobject(py)?.unbind())
}

pub(crate) use {from_rust_enum, from_rust_struct, from_rust_unit_enum};

#[cfg(test)]
mod tests {
    use pyo3::exceptions::PyRuntimeError;
    use pyo3::prelude::*;

    use super::Conversion;

    #[test]
    fn char_index_converts_through_the_text() {
        Python::initialize();
        Python::attach(|py| {
            let cx = Conversion::new(py, "\u{e9}x");
            assert_eq!(cx.char_index(2).ok(), Some(1));
            assert_eq!(cx.char_index(3).ok(), Some(2));
        });
    }

    #[test]
    fn invalid_offset_raises_runtime_error_naming_the_offset() {
        Python::initialize();
        Python::attach(|py| {
            let cx = Conversion::new(py, "\u{e9}x");
            for byte_offset in [1, 4] {
                let failure = cx.char_index(byte_offset).map_err(|error| {
                    (
                        error.is_instance_of::<PyRuntimeError>(py),
                        error.value(py).to_string(),
                    )
                });
                let message = format!(
                    "brush-parser reported an invalid offset: byte offset {byte_offset} is not a \
                     char boundary of the 3-byte text"
                );
                assert_eq!(failure, Err((true, message)));
            }
        });
    }
}
