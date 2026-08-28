from setuptools import find_packages, setup

with open("README.md", "r", encoding="utf-8") as arq:
    readme = arq.read()

setup(
    name="py_reinf",
    version="0.2.2",
    license="MIT License",
    author="Yuri Gomes",
    long_description=readme,
    long_description_content_type="text/markdown",
    author_email="yurialdegomes@gmail.com",
    keywords="efd-reinf reinf sped receita-federal",
    description="Wrapper não oficial para comunicação com a EFD-Reinf (Receita Federal)",
    packages=find_packages(include=["py_reinf", "py_reinf.*"]),
    install_requires=[
        "requests>=2.31",
        "lxml>=5.2",
        "signxml>=4.0",
        "cryptography>=42.0",
        "requests-pkcs12>=1.25",
    ],
    python_requires=">=3.10",
)
