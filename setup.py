from setuptools import setup, find_packages

setup(
    name='deep_value',
    version='0.1.0',
    packages=find_packages(),
    install_requires=[
        'requests',
        'PyYAML',
        'pandas',
    ],
)