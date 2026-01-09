import math
from typing import List, Optional, Tuple, Union

from pydantic import Field

from .common import StrictBaseModel


class ThreeDimensional(StrictBaseModel):
    X: Union[int, float]
    Y: Union[int, float]
    Z: Union[int, float]

    @property
    def non_zero(self) -> bool:
        return self.X != 0 or self.Y != 0 or self.Z != 0

    def rounded(self) -> "ThreeDimensional":
        return self.__class__(
            X=math.ceil(self.X), Y=math.ceil(self.Y), Z=math.ceil(self.Z)
        )

    def rounded_to(self, decimal_places: int) -> "ThreeDimensional":
        """
        Return a new ThreeDimensional with each component rounded according to custom rules:
        - If the first decimal digit is 0, round toward zero.
        - If it's non-zero, round away from zero (ceil for positive, floor for negative).
        """

        def smart_round(value: float) -> float:
            factor = 10**decimal_places
            scaled = abs(value) * 10  # check first decimal digit
            first_decimal_digit = int(scaled) % 10

            if first_decimal_digit == 0:
                # Round toward zero
                return math.trunc(value * factor) / factor
            else:
                # Round away from zero
                return (
                    math.ceil(value * factor) / factor
                    if value > 0
                    else math.floor(value * factor) / factor
                )

        return self.__class__(
            X=smart_round(self.X),
            Y=smart_round(self.Y),
            Z=smart_round(self.Z),
        )

    def add(self, other: "ThreeDimensional") -> "ThreeDimensional":
        """
        Return the element-wise sum of this vector and another.
        """
        data = self.model_dump()
        data["X"] += other.X
        data["Y"] += other.Y
        data["Z"] += other.Z

        return self.__class__(**data)

    def __add__(self, other: "ThreeDimensional") -> "ThreeDimensional":
        return self.add(other)

    def subtract(self, other: "ThreeDimensional") -> "ThreeDimensional":
        """
        Return the element-wise difference of this vector and another.
        """
        data = self.model_dump()
        data["X"] -= other.X
        data["Y"] -= other.Y
        data["Z"] -= other.Z

        return self.__class__(**data)

    def __sub__(self, other: "ThreeDimensional") -> "ThreeDimensional":
        return self.subtract(other)

    def multiply(self, scalar: Union[int, float]) -> "ThreeDimensional":
        """
        Multiply each coordinate by a scalar.
        """
        if scalar == 0:
            raise ValueError("Multiplication by zero is not allowed.")

        data = self.model_dump()
        data["X"] *= scalar
        data["Y"] *= scalar
        data["Z"] *= scalar

        return self.__class__(**data)

    def __mul__(self, scalar: Union[int, float]) -> "ThreeDimensional":
        return self.multiply(scalar)

    def divide(self, scalar: Union[int, float]) -> "ThreeDimensional":
        """
        Divide each coordinate by a scalar.
        """
        if scalar == 0:
            raise ValueError("Division by zero is not allowed.")

        data = self.model_dump()
        data["X"] /= scalar
        data["Y"] /= scalar
        data["Z"] /= scalar

        return self.__class__(**data)

    def __truediv__(self, scalar: Union[int, float]) -> "ThreeDimensional":
        return self.divide(scalar)

    def all_less_than(self, other: "ThreeDimensional") -> bool:
        """
        Return True if all components of self are strictly less than the corresponding components in other.
        """
        return self.X < other.X and self.Y < other.Y and self.Z < other.Z

    def __lt__(self, other: "ThreeDimensional") -> bool:
        return self.all_less_than(other)

    def all_greater_than(self, other: "ThreeDimensional") -> bool:
        """
        Return True if all components of self are strictly greater than the corresponding components in other.
        """
        return self.X > other.X and self.Y > other.Y and self.Z > other.Z

    def __gt__(self, other: "ThreeDimensional") -> bool:
        return self.all_greater_than(other)

    def all_less_than_or_equal(self, other: "ThreeDimensional") -> bool:
        """
        Return True if all components of self are less than or equal to the corresponding components in other.
        """
        return self.X <= other.X and self.Y <= other.Y and self.Z <= other.Z

    def __le__(self, other: "ThreeDimensional") -> bool:
        return self.all_less_than_or_equal(other)

    def all_greater_than_or_equal(self, other: "ThreeDimensional") -> bool:
        """
        Return True if all components of self are greater than or equal to the corresponding components in other.
        """
        return self.X >= other.X and self.Y >= other.Y and self.Z >= other.Z

    def __ge__(self, other: "ThreeDimensional") -> bool:
        return self.all_greater_than_or_equal(other)

    def any_less_than(self, other: "ThreeDimensional") -> bool:
        """
        Return True if any component of self is strictly less than the corresponding component in other.
        """
        return self.X < other.X or self.Y < other.Y or self.Z < other.Z

    def any_greater_than(self, other: "ThreeDimensional") -> bool:
        """
        Return True if any component of self is strictly greater than the corresponding component in other.
        """
        return self.X > other.X or self.Y > other.Y or self.Z > other.Z

    def any_less_than_or_equal(self, other: "ThreeDimensional") -> bool:
        """
        Return True if any component of self is less than or equal to the corresponding component in other.
        """
        return self.X <= other.X or self.Y <= other.Y or self.Z <= other.Z

    def any_greater_than_or_equal(self, other: "ThreeDimensional") -> bool:
        """
        Return True if any component of self is greater than or equal to the corresponding component in other.
        """
        return self.X >= other.X or self.Y >= other.Y or self.Z >= other.Z

    def excess_over(self, other: "ThreeDimensional") -> "ThreeDimensional":
        """
        Return a vector representing the positive exceedance of self over other.
        If a component in self is less than or equal to the corresponding component in other, it is set to 0.
        """
        return self.__class__(
            X=max(0, self.X - other.X),
            Y=max(0, self.Y - other.Y),
            Z=max(0, self.Z - other.Z),
        )

    def excess_under(self, other: "ThreeDimensional") -> "ThreeDimensional":
        """
        Return a vector representing the negative exceedance (undershoot) of self under other.
        If a component in self is greater than or equal to the corresponding component in other, it is set to 0.
        """
        return self.__class__(
            X=max(0, other.X - self.X),
            Y=max(0, other.Y - self.Y),
            Z=max(0, other.Z - self.Z),
        )

    def elementwise_min(self, other: "ThreeDimensional") -> "ThreeDimensional":
        """
        Element-wise min between this and another ThreeDimensional instance.
        """
        data = self.model_dump()
        data["X"] = min(self.X, other.X)
        data["Y"] = min(self.Y, other.Y)
        data["Z"] = min(self.Z, other.Z)

        return self.__class__(**data)

    def elementwise_max(self, other: "ThreeDimensional") -> "ThreeDimensional":
        """
        Element-wise max between this and another ThreeDimensional instance.
        """
        data = self.model_dump()
        data["X"] = max(self.X, other.X)
        data["Y"] = max(self.Y, other.Y)
        data["Z"] = max(self.Z, other.Z)

        return self.__class__(**data)

    def elementwise_min_scalar(self, scalar: float) -> "ThreeDimensional":
        """
        Element-wise min between this and a scalar.
        """
        data = self.model_dump()
        data["X"] = min(self.X, scalar)
        data["Y"] = min(self.Y, scalar)
        data["Z"] = min(self.Z, scalar)

        return self.__class__(**data)

    def elementwise_max_scalar(self, scalar) -> "ThreeDimensional":
        """
        Element-wise max between this and a scalar.
        """
        data = self.model_dump()
        data["X"] = max(self.X, scalar)
        data["Y"] = max(self.Y, scalar)
        data["Z"] = max(self.Z, scalar)

        return self.__class__(**data)

    def adjust_position(self, adjustment: "ThreeDimensional") -> "ThreeDimensional":
        return self.__class__(
            X=self.X + adjustment.X, Y=self.Y + adjustment.Y, Z=self.Z + adjustment.Z
        )


class CartesianCoordinate(ThreeDimensional):
    coords_define_midbottom: bool = Field(default=False)

    def as_three_dimensional(self) -> ThreeDimensional:
        """
        Return a ThreeDimensional instance with the same X, Y, Z values.
        Useful for decoupling spatial math from coordinate-specific metadata.
        """
        return ThreeDimensional(X=self.X, Y=self.Y, Z=self.Z)

    @classmethod
    def from_three_dimensional(
        cls, three_dimensional: ThreeDimensional
    ) -> "CartesianCoordinate":
        return cls(X=three_dimensional.X, Y=three_dimensional.Y, Z=three_dimensional.Z)


class BoundingBox(StrictBaseModel):
    max: ThreeDimensional
    min: ThreeDimensional

    @property
    def workable_area(self) -> ThreeDimensional:
        return self.max - self.min

    def rounded(self, decimal_places: int = 1) -> "BoundingBox":
        return BoundingBox(
            max=self.max.rounded_to(decimal_places),
            min=self.min.rounded_to(decimal_places),
        )


class SceneSize(BoundingBox):
    pass


class AssetAndDescriptionAndBoundingBox(StrictBaseModel):
    uid: str
    name: str
    description: str
    bounding_box: ThreeDimensional


class AssetAndPosition(StrictBaseModel):
    uid: str
    name: str
    coordinates: CartesianCoordinate
    bbox_size: ThreeDimensional
    rotation: Optional[Union[int, float]] = None
    boundary_collisions: Optional[Tuple[ThreeDimensional, ThreeDimensional]] = None
    asset_collisions: Optional[List["AssetAndPosition"]] = Field(default_factory=list)

    @property
    def has_boundary_collisions(self) -> bool:
        return self.boundary_collisions is not None

    @property
    def has_asset_collisions(self) -> bool:
        return len(self.asset_collisions) > 0

    @property
    def centre_position(self) -> ThreeDimensional:
        return ThreeDimensional(
            X=self.coordinates.X,
            Y=self.coordinates.Y,
            Z=(
                self.coordinates.Z + self.bbox_size.Z / 2
                if self.coordinates.coords_define_midbottom
                else self.coordinates.Z
            ),
        )

    @property
    def max_position(self) -> ThreeDimensional:
        return self.centre_position + self.bbox_size / 2

    @property
    def min_position(self) -> ThreeDimensional:
        return self.centre_position - self.bbox_size / 2

    def calculate_boundary_violation(
        self, scene_size: SceneSize
    ) -> Tuple[ThreeDimensional, ThreeDimensional]:
        """
        Returns two vectors indicating how much this asset exceeds the maximum and minimum scene boundary along each axis.
        Each component is positive if the asset exceeds the boundary, else 0.
        """
        exceed_max: ThreeDimensional = self.max_position.excess_over(scene_size.max)
        exceed_min: ThreeDimensional = self.min_position.excess_under(scene_size.min)

        return exceed_max, exceed_min

    def calculate_overhang_with(self, other: "AssetAndPosition") -> ThreeDimensional:
        """
        Calculate the axis-aligned overhang (i.e., spatial intersection) between this asset and another.
        Returns a ThreeDimensional vector indicating the amount of overlap along each axis.
        If there is no collision (i.e. separation along any axis), returns a zero vector.
        """
        # Get this asset's bounding box corners
        self_min_corner: ThreeDimensional = self.min_position
        self_max_corner: ThreeDimensional = self.max_position
        # Get the other asset's bounding box corners
        other_min_corner: ThreeDimensional = other.min_position
        other_max_corner: ThreeDimensional = other.max_position

        # Calculate the overlapping region's bounding box:
        intersection_min_corner: ThreeDimensional = self_min_corner.elementwise_max(
            other_min_corner
        )  # The maximum possible lower corner of intersection
        intersection_max_corner: ThreeDimensional = self_max_corner.elementwise_min(
            other_max_corner
        )  # The minimum possible upper corner of intersection

        # Compute the size of the overlapping region (can be negative or zero if separated)
        intersection_size: ThreeDimensional = (
            intersection_max_corner - intersection_min_corner
        )

        # Apply Separating Axis Theorem:
        if intersection_size.any_less_than_or_equal(ThreeDimensional(X=0, Y=0, Z=0)):
            # If there is separation along any axis, there is no intersection
            return ThreeDimensional(X=0, Y=0, Z=0)

        return intersection_size

    def intersects(self, other: "AssetAndPosition") -> bool:
        """
        Return True if this asset intersects (collides) with the other asset.
        Uses axis-aligned bounding box (AABB) collision logic:
        there is an intersection only if there is no separation along all three axes.
        """
        # Get bounding box corners
        self_min: ThreeDimensional = self.min_position
        self_max: ThreeDimensional = self.max_position
        other_min: ThreeDimensional = other.min_position
        other_max: ThreeDimensional = other.max_position

        # Check for separation along any axis (Separating Axis Theorem)
        separated_on_x = self_max.X <= other_min.X or self_min.X >= other_max.X
        separated_on_y = self_max.Y <= other_min.Y or self_min.Y >= other_max.Y
        separated_on_z = self_max.Z <= other_min.Z or self_min.Z >= other_max.Z

        return not (separated_on_x or separated_on_y or separated_on_z)


class AssetIdAndNameAndCoordinates(StrictBaseModel):
    uid: str
    name: Optional[str] = None
    coordinates: ThreeDimensional


class SceneComposition(StrictBaseModel):
    assets: List[AssetIdAndNameAndCoordinates]
