import sys
from argparse import ArgumentParser
from importlib.metadata import Distribution, PackageNotFoundError, distribution

from pydantic import BaseModel, ConfigDict


class PackageQuery(BaseModel):
    """Represents the result of a package distribution query, which has
    the following attributes:
    - package: The name of the package queried.
    - error_message: An error message if the query was unsuccessful, or None if
        successful.
    - dist: The distribution if the query was successful, or None if unsuccessful.
    - success: A boolean indicating whether the query was successful.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)
    package: str
    error_message: str | None
    dist: Distribution | None
    success: bool


def get_dist(package: str) -> PackageQuery:
    """Get the distribution of a package.

    Args:
        package (str): The name of the package.

    Returns:
        PackageQuery: The result of the distribution information query, which has
        the following attributes:
            - package: The name of the package queried.
            - error_message: An error message if the query was unsuccessful, or None if
                successful.
            - dist: The distribution if the query was successful, or None if
                unsuccessful.
            - success: A boolean indicating whether the query was successful.
    """
    if package in sys.stdlib_module_names or package in sys.builtin_module_names:
        msg = (
            f'Package "{package}" is standard or builtin library. No distribution'
            f" information available."
        )
        return PackageQuery(
            package=package, error_message=msg, dist=None, success=False
        )
    try:
        dist = distribution(package)
        return PackageQuery(
            package=package, error_message=None, dist=dist, success=True
        )
    except PackageNotFoundError:
        msg = f"No distribution information was found for {package}"
        return PackageQuery(
            package=package, error_message=msg, dist=None, success=False
        )


def export_package_metadata():
    """CLI entrypoint for getting package metadata information.

    It accepts a package name as an argument and returns the distribution
    information for that package, if available. If the package is not found
    or is a standard/builtin library, it returns an appropriate error message.

    The CLI also has options to print the information to the console or export
    it to a file in the current directory.
    """
    parser = ArgumentParser(description="Export the metadata information of a package.")
    parser.add_argument(
        "package", help="The package for which to obtain metadata information"
    )
    parser.add_argument(
        "-f",
        "--filename",
        type=str,
        help="The name of the file to which the metadata information will be exported. "
        "If not provided, it will be saved in the current directory with name <package>"
        "_<version>_dist_info.md.",
    )
    parser.add_argument(
        "-p",
        "--print",
        action="store_true",
        help="Print the metadata information to the console.",
    )
    args = parser.parse_args()
    result = get_dist(args.package)
    if not result.success:
        print(result.error_message)
        return
    msg = f"# Metadata information for package {result.package}\n"
    dic = dict(result.dist.metadata.items())
    order_keys = list(dic.keys())
    if "Description" in order_keys:
        order_keys.remove("Description")
    for k in order_keys:
        v = dic.get(k, None)
        if v is None:
            continue
        msg += f"{k}: {v}" + "\n\n"
    if result.dist.entry_points:
        msg += f"entry_points: {result.dist.entry_points}\n\n"
    if result.dist.origin:
        msg += f"origin: {result.dist.origin}\n\n"
    if "Description" in dic and dic["Description"] is not None:
        msg += f"{dic['Description']}"
    msg = msg.strip() + "\n"
    if args.print:
        print(msg)
    filename = args.filename or f"{result.package}_{result.dist.version}_dist_info.md"
    with open(filename, "w") as f:
        f.write(msg)


if __name__ == "__main__":
    export_package_metadata()
