/* boundary_mod.c: three faults at the C boundary, each with its fix.
 * Build: sh build.sh (needs gcc and the Python headers). */
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <stdlib.h>

/* A slow checksum over a buffer, run `rounds` times. */
static unsigned long sum_rounds(const unsigned char *p, Py_ssize_t n, long rounds,
                                int check_signals)
{
    unsigned long acc = 0;
    for (long r = 0; r < rounds; r++) {
        for (Py_ssize_t i = 0; i < n; i++) acc = acc * 31u + p[i];
        if (check_signals && PyErr_CheckSignals() < 0) return 0; /* Ctrl+C */
    }
    return acc;
}

static PyObject *checksum(PyObject *self, PyObject *args, int check_signals)
{
    Py_buffer buf;
    long rounds;
    if (!PyArg_ParseTuple(args, "y*l", &buf, &rounds)) return NULL;
    unsigned long acc = sum_rounds(buf.buf, buf.len, rounds, check_signals);
    PyBuffer_Release(&buf);
    if (PyErr_Occurred()) return NULL; /* KeyboardInterrupt from the handler */
    return PyLong_FromUnsignedLong(acc);
}

static PyObject *checksum_blind(PyObject *self, PyObject *args)
{
    return checksum(self, args, 0);
}

static PyObject *checksum_checked(PyObject *self, PyObject *args)
{
    return checksum(self, args, 1);
}

/* Returns (n, n). Leaky: "O" adds a reference and the one from
 * PyLong_FromLong is never released, so every result int leaks. */
static PyObject *pair_leaky(PyObject *self, PyObject *arg)
{
    long n = PyLong_AsLong(arg);
    if (n == -1 && PyErr_Occurred()) return NULL;
    PyObject *v = PyLong_FromLong(n);
    if (v == NULL) return NULL;
    return Py_BuildValue("(OO)", v, v);
}

/* Fixed: "N" hands over the reference instead of adding one. */
static PyObject *pair_fixed(PyObject *self, PyObject *arg)
{
    long n = PyLong_AsLong(arg);
    if (n == -1 && PyErr_Occurred()) return NULL;
    PyObject *v = PyLong_FromLong(n);
    if (v == NULL) return NULL;
    return Py_BuildValue("(ON)", v, v);
}

/* Keeps a reference to obj that nothing ever releases. */
static PyObject *remember(PyObject *self, PyObject *obj)
{
    Py_INCREF(obj);
    Py_RETURN_NONE;
}

/* A plain malloc that is never freed: invisible to tracemalloc. */
static PyObject *scratch_leaky(PyObject *self, PyObject *noargs)
{
    char *p = malloc(64);
    if (p == NULL) return PyErr_NoMemory();
    p[0] = 1;
    Py_RETURN_NONE;
}

static PyMethodDef methods[] = {
    {"checksum_blind", checksum_blind, METH_VARARGS, "Never checks for signals."},
    {"checksum_checked", checksum_checked, METH_VARARGS, "Checks once per round."},
    {"pair_leaky", pair_leaky, METH_O, "Returns (n, n) and leaks n."},
    {"pair_fixed", pair_fixed, METH_O, "Returns (n, n)."},
    {"remember", remember, METH_O, "Leaks one reference to obj."},
    {"scratch_leaky", scratch_leaky, METH_NOARGS, "Leaks 64 bytes of malloc."},
    {NULL, NULL, 0, NULL},
};

static struct PyModuleDef module = {
    PyModuleDef_HEAD_INIT, "boundary_mod", NULL, -1, methods, NULL, NULL, NULL, NULL,
};

PyMODINIT_FUNC PyInit_boundary_mod(void) { return PyModule_Create(&module); }
