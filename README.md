# 3d-agentic-rag-utils
Utils for 3D Scene Building with 3D Agentic RAG.

## Development
To build the necessary packages that Python will require, create a source distribution and a wheel that can later be uploaded to repositories like [PyPi](https://pypi.org), and integrate development changes, run the following command from the base directory:
```bash
python -m build
```

## Usage
(Dev) To install the package locally in editable mode:
```bash
pip install -e .
```

With an extra:
```bash
pip install -e .[extra]
```

To use this package, install it from source with the following command:
```bash
pip install git+https://github.com/3D-Intelligence/eng-3d-python-utils.git

pip install git+https://github.com/3D-Intelligence/eng-3d-python-utils.git@main#egg=si_python_utils[llms]
```

```bash
pip install git+https://<YOUR-USERNAME>:<YOUR-PERSONAL-ACCESS-TOKEN>@github.com/3D-Intelligence/eng-3d-python-utils.git
```