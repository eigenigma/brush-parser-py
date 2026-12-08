use pyo3::prelude::*;
use pyo3::types::{PyBool, PyString, PyTuple, PyType};

fn match_args<'py>(cls: &Bound<'py, PyType>) -> PyResult<Bound<'py, PyTuple>> {
    Ok(cls.getattr("__match_args__")?.cast_into::<PyTuple>()?)
}

/// Equal when the class matches and every `__match_args__` field is equal;
/// `NotImplemented` for any other class, so Python tries the reflected
/// comparison.
pub fn structural_eq<'py>(
    slf: &Bound<'py, PyAny>,
    other: &Bound<'py, PyAny>,
) -> PyResult<Bound<'py, PyAny>> {
    let py = slf.py();
    let cls = slf.get_type();
    if !other.get_type().is(&cls) {
        return Ok(py.NotImplemented().into_bound(py));
    }
    for name in match_args(&cls)?.iter() {
        let name = name.cast_into::<PyString>()?;
        if !slf.getattr(&name)?.eq(other.getattr(&name)?)? {
            return Ok(PyBool::new(py, false).to_owned().into_any());
        }
    }
    Ok(PyBool::new(py, true).to_owned().into_any())
}

pub type NodeReduction<'py> = (Bound<'py, PyType>, Bound<'py, PyTuple>);

pub type MemberReduction<'py> = (Bound<'py, PyAny>, (Bound<'py, PyType>, &'static str));

/// `(cls, args)` over `__match_args__`, so `pickle` and `copy` rebuild the
/// node through its positional constructor.
pub fn structural_reduce<'py>(slf: &Bound<'py, PyAny>) -> PyResult<NodeReduction<'py>> {
    let cls = slf.get_type();
    let args = match_args(&cls)?
        .iter()
        .map(|name| slf.getattr(name.cast_into::<PyString>()?))
        .collect::<PyResult<Vec<_>>>()?;
    Ok((cls, PyTuple::new(slf.py(), args)?))
}

/// `Qualname(field=repr, ...)` over the class's `__match_args__`.
pub fn structural_repr(slf: &Bound<'_, PyAny>) -> PyResult<String> {
    let cls = slf.get_type();
    let mut fields = Vec::new();
    for name in match_args(&cls)?.iter() {
        let name = name.cast_into::<PyString>()?;
        let value = slf.getattr(&name)?.repr()?;
        fields.push(format!("{name}={value}"));
    }
    Ok(format!("{}({})", cls.qualname()?, fields.join(", ")))
}

macro_rules! node_methods {
    ($name:ident { $($specific:item)* }) => {
        #[::pyo3::pymethods]
        impl $name {
            $($specific)*

            #[classattr]
            const __hash__: Option<::pyo3::Py<::pyo3::PyAny>> = None;

            fn __eq__<'py>(
                slf: &::pyo3::Bound<'py, Self>,
                other: &::pyo3::Bound<'py, ::pyo3::PyAny>,
            ) -> ::pyo3::PyResult<::pyo3::Bound<'py, ::pyo3::PyAny>> {
                $crate::node::structural_eq(slf.as_any(), other)
            }

            fn __repr__(slf: &::pyo3::Bound<'_, Self>) -> ::pyo3::PyResult<String> {
                $crate::node::structural_repr(slf.as_any())
            }

            fn __reduce__<'py>(
                slf: &::pyo3::Bound<'py, Self>,
            ) -> ::pyo3::PyResult<$crate::node::NodeReduction<'py>> {
                $crate::node::structural_reduce(slf.as_any())
            }
        }
    };
}

/// Defines a frozen struct node with a positional constructor, getters for
/// every field, `__match_args__`, structural equality, `__hash__ = None` and
/// `__reduce__`.
macro_rules! node_struct {
    (
        $(#[$meta:meta])*
        $name:ident { $( $(#[$field_meta:meta])* $field:ident : $ty:ty ),+ $(,)? }
    ) => {
        $(#[$meta])*
        #[::pyo3::pyclass(frozen, get_all, module = "brush_parser._core")]
        pub struct $name {
            $( $(#[$field_meta])* pub(crate) $field: $ty, )+
        }

        $crate::node::node_methods!($name {
            #[new]
            fn new($($field: $ty),+) -> Self {
                Self { $($field),+ }
            }

            #[classattr]
            fn __match_args__(
                py: ::pyo3::Python<'_>,
            ) -> ::pyo3::PyResult<::pyo3::Bound<'_, ::pyo3::types::PyTuple>> {
                ::pyo3::types::PyTuple::new(py, [$(stringify!($field)),+])
            }
        });
    };
}

/// Defines a complex enum node: one frozen subclass per variant with the
/// constructor and `__match_args__` pyo3 generates, plus structural equality,
/// `__hash__ = None` and `__reduce__` inherited from the base class.
macro_rules! node_enum {
    (
        $(#[$meta:meta])*
        $name:ident {
            $(
                $(#[$variant_meta:meta])*
                $variant:ident { $( $(#[$field_meta:meta])* $field:ident : $ty:ty ),* $(,)? }
            ),+ $(,)?
        }
    ) => {
        $(#[$meta])*
        #[::pyo3::pyclass(module = "brush_parser._core")]
        pub enum $name {
            $( $(#[$variant_meta])* $variant { $( $(#[$field_meta])* $field: $ty ),* }, )+
        }

        $crate::node::node_methods!($name {});
    };
}

/// Defines a unit-only enum as a pyo3 simple enum with `PartialEq` equality,
/// `__hash__ = None` and `__reduce__` through `getattr(cls, name)`.
macro_rules! unit_enum {
    (
        $(#[$meta:meta])*
        $rust:path => $name:ident { $( $(#[$variant_meta:meta])* $variant:ident ),+ $(,)? }
    ) => {
        $(#[$meta])*
        #[::pyo3::pyclass(frozen, eq, module = "brush_parser._core")]
        #[derive(Clone, Copy, PartialEq, Eq)]
        pub enum $name {
            $( $(#[$variant_meta])* $variant, )+
        }

        #[::pyo3::pymethods]
        impl $name {
            #[classattr]
            const __hash__: Option<::pyo3::Py<::pyo3::PyAny>> = None;

            fn __reduce__<'py>(
                slf: &::pyo3::Bound<'py, Self>,
            ) -> ::pyo3::PyResult<$crate::node::MemberReduction<'py>> {
                let member = match *slf.get() {
                    $( Self::$variant => stringify!($variant), )+
                };
                $crate::node::member_reduce(slf.as_any(), member)
            }
        }

        impl $name {
            const MEMBER_COUNT: usize = [$(stringify!($variant)),+].len();

            fn members() -> &'static ::pyo3::sync::PyOnceLock<[::pyo3::Py<Self>; Self::MEMBER_COUNT]> {
                static MEMBERS: ::pyo3::sync::PyOnceLock<[::pyo3::Py<$name>; $name::MEMBER_COUNT]> =
                    ::pyo3::sync::PyOnceLock::new();
                &MEMBERS
            }

            pub(crate) fn cache_members(py: ::pyo3::Python<'_>) -> ::pyo3::PyResult<()> {
                Self::members().get_or_try_init(py, || -> ::pyo3::PyResult<_> {
                    let cls = py.get_type::<Self>();
                    Ok([$(cls.getattr(stringify!($variant))?.cast_into::<Self>()?.unbind()),+])
                })?;
                Ok(())
            }
        }

        impl $crate::convert::FromRust<$rust> for ::pyo3::Py<$name> {
            fn from_rust(
                cx: &$crate::convert::Conversion<'_, '_>,
                value: &$rust,
            ) -> ::pyo3::PyResult<Self> {
                use $rust as Upstream;
                let index = match value {
                    $( Upstream::$variant => $name::$variant as usize, )+
                };
                let py = cx.py();
                let members = $name::members().get(py).ok_or_else(|| {
                    ::pyo3::exceptions::PyRuntimeError::new_err(concat!(
                        stringify!($name), " members were not initialized"
                    ))
                })?;
                Ok(members[index].clone_ref(py))
            }
        }
    };
}

/// `(getattr, (cls, member))`, so `pickle` and `copy` resolve a unit-enum
/// member back to the class attribute.
pub fn member_reduce<'py>(
    slf: &Bound<'py, PyAny>,
    member: &'static str,
) -> PyResult<MemberReduction<'py>> {
    let getattr = slf.py().import("builtins")?.getattr("getattr")?;
    Ok((getattr, (slf.get_type(), member)))
}

pub(crate) use {node_enum, node_methods, node_struct, unit_enum};
