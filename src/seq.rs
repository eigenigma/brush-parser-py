use std::convert::Infallible;
use std::marker::PhantomData;

use pyo3::Borrowed;
use pyo3::conversion::FromPyObjectOwned;
use pyo3::prelude::*;
use pyo3::types::PyTuple;

use crate::convert::{Conversion, FromRust};

/// Holds `Py<PyTuple>` so getters hand out the same tuple object every time;
/// `T` specifies how elements are converted to and extracted from Python.
pub struct Seq<T> {
    tuple: Py<PyTuple>,
    element: PhantomData<fn() -> T>,
}

impl<T> Seq<T> {
    fn from_items<'py>(py: Python<'py>, items: Vec<T>) -> PyResult<Self>
    where
        T: IntoPyObject<'py>,
    {
        Ok(Self {
            tuple: PyTuple::new(py, items)?.unbind(),
            element: PhantomData,
        })
    }
}

impl<T, U> FromRust<Vec<T>> for Seq<U>
where
    U: FromRust<T> + for<'py> IntoPyObject<'py>,
{
    fn from_rust(cx: &Conversion<'_, '_>, value: &Vec<T>) -> PyResult<Self> {
        let items = value
            .iter()
            .map(|item| U::from_rust(cx, item))
            .collect::<PyResult<Vec<_>>>()?;
        Self::from_items(cx.py(), items)
    }
}

impl<'a, 'py, T> FromPyObject<'a, 'py> for Seq<T>
where
    T: FromPyObjectOwned<'py> + IntoPyObject<'py>,
{
    type Error = PyErr;

    fn extract(obj: Borrowed<'a, 'py, PyAny>) -> PyResult<Self> {
        let items: Vec<T> = obj.extract()?;
        Self::from_items(obj.py(), items)
    }
}

impl<'py, T> IntoPyObject<'py> for Seq<T> {
    type Target = PyTuple;
    type Output = Bound<'py, PyTuple>;
    type Error = Infallible;

    fn into_pyobject(self, py: Python<'py>) -> Result<Self::Output, Self::Error> {
        Ok(self.tuple.into_bound(py))
    }
}

impl<'a, 'py, T: 'a> IntoPyObject<'py> for &'a Seq<T> {
    type Target = PyTuple;
    type Output = Borrowed<'a, 'py, PyTuple>;
    type Error = Infallible;

    fn into_pyobject(self, py: Python<'py>) -> Result<Self::Output, Self::Error> {
        Ok(self.tuple.bind_borrowed(py))
    }
}
