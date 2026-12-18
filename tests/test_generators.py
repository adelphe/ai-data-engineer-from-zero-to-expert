"""Tests for the Northpeak data generators."""

import pytest

from datasets.generators import (
    GeneratorConfig,
    Scale,
    ProductGenerator,
    CustomerGenerator,
    StoreGenerator,
)


class TestGeneratorConfig:
    """Tests for GeneratorConfig."""

    def test_default_config(self):
        """Test default configuration values."""
        config = GeneratorConfig()

        assert config.scale == Scale.SMALL
        assert config.seed == 42
        assert config.inject_defects is True
        assert config.defect_rate == 0.02

    def test_multiplier(self):
        """Test scale multiplier."""
        small = GeneratorConfig(scale=Scale.SMALL)
        medium = GeneratorConfig(scale=Scale.MEDIUM)
        large = GeneratorConfig(scale=Scale.LARGE)

        assert small.multiplier == 1
        assert medium.multiplier == 10
        assert large.multiplier == 100

    def test_get_count(self):
        """Test count scaling."""
        config = GeneratorConfig(scale=Scale.MEDIUM)

        assert config.get_count(100) == 1000  # 100 * 10


class TestProductGenerator:
    """Tests for ProductGenerator."""

    def test_generates_products(self):
        """Test that products are generated."""
        config = GeneratorConfig(scale=Scale.SMALL)
        generator = ProductGenerator(config)

        products = list(generator.generate())

        assert len(products) == 500  # BASE_COUNTS["products"]

    def test_product_fields(self):
        """Test that products have required fields."""
        config = GeneratorConfig(scale=Scale.SMALL)
        generator = ProductGenerator(config)

        products = list(generator.generate())
        product = products[0]

        assert "id" in product
        assert "name" in product
        assert "category" in product
        assert "brand" in product
        assert "price" in product
        assert "cost" in product

    def test_deterministic(self):
        """Test that generation is deterministic."""
        config1 = GeneratorConfig(seed=42)
        config2 = GeneratorConfig(seed=42)

        products1 = list(ProductGenerator(config1).generate())
        products2 = list(ProductGenerator(config2).generate())

        assert products1[0]["id"] == products2[0]["id"]
        assert products1[0]["name"] == products2[0]["name"]

    def test_different_seed_different_data(self):
        """Test that different seeds produce different data."""
        config1 = GeneratorConfig(seed=42)
        config2 = GeneratorConfig(seed=123)

        products1 = list(ProductGenerator(config1).generate())
        products2 = list(ProductGenerator(config2).generate())

        # Names should be different with different seeds
        assert products1[0]["name"] != products2[0]["name"]


class TestCustomerGenerator:
    """Tests for CustomerGenerator."""

    def test_generates_customers(self):
        """Test that customers are generated."""
        config = GeneratorConfig(scale=Scale.SMALL)
        generator = CustomerGenerator(config)

        customers = list(generator.generate())

        assert len(customers) == 2000  # BASE_COUNTS["customers"]

    def test_customer_fields(self):
        """Test that customers have required fields."""
        config = GeneratorConfig(scale=Scale.SMALL)
        generator = CustomerGenerator(config)

        customers = list(generator.generate())
        customer = customers[0]

        assert "id" in customer
        assert "name" in customer
        assert "email" in customer
        assert "region" in customer
        assert "tier" in customer


class TestStoreGenerator:
    """Tests for StoreGenerator."""

    def test_generates_stores(self):
        """Test that stores are generated."""
        config = GeneratorConfig(scale=Scale.SMALL)
        generator = StoreGenerator(config)

        stores = list(generator.generate())

        # Stores are fixed count, not scaled
        assert len(stores) == 40

    def test_store_regions(self):
        """Test that stores have valid regions."""
        config = GeneratorConfig()
        generator = StoreGenerator(config)

        stores = list(generator.generate())
        regions = {s["region"] for s in stores}

        assert regions == {"EU", "UK", "US"}


class TestDefectInjection:
    """Tests for defect injection."""

    def test_defects_can_be_disabled(self):
        """Test that defects can be disabled."""
        config = GeneratorConfig(inject_defects=False)
        generator = ProductGenerator(config)

        # With defects disabled, should_inject_defect always returns False
        for _ in range(100):
            assert not generator.should_inject_defect()

    def test_defects_are_injected_at_rate(self):
        """Test that defects are injected approximately at the configured rate."""
        config = GeneratorConfig(defect_rate=0.5)  # 50% rate for testing
        generator = ProductGenerator(config)

        # Sample many times
        defect_count = sum(
            1 for _ in range(1000) if generator.should_inject_defect()
        )

        # Should be roughly 50% with some variance
        assert 400 < defect_count < 600
