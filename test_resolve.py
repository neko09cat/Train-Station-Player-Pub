"""
resolve.pyのテストコード
テンプレート解決機能をテストします
"""
import pytest
import resolve


class TestResolve:
    """resolve関数のテストクラス"""
    
    def test_simple_string_template(self):
        """シンプルな文字列テンプレートのテスト"""
        node = "{train.name}"
        state = {"train": {"name": "のぞみ"}}
        components = {}
        result = resolve.resolve(node, state, components)
        assert result == ["のぞみ"]
    
    def test_list_template(self):
        """リスト形式のテンプレートのテスト"""
        node = ["mamonaku", "nagoya", "desu"]
        state = {}
        components = {}
        result = resolve.resolve(node, state, components)
        assert result == ["mamonaku", "nagoya", "desu"]
    
    def test_component_function(self):
        """component関数のテスト"""
        node = {"function": "component", "params": {"id": "greeting"}}
        state = {}
        components = {"greeting": ["hello", "world"]}
        result = resolve.resolve(node, state, components)
        assert result == ["hello", "world"]
    
    def test_switch_function_with_string(self):
        """switch関数（文字列値）のテスト"""
        node = {
            "function": "switch",
            "params": {
                "variable": "train.type",
                "cases": {
                    "limited_express": ["tokkyuu"],
                    "local": ["futsu"],
                    "default": ["unknown"]
                }
            }
        }
        state = {"train": {"type": "limited_express"}}
        components = {}
        result = resolve.resolve(node, state, components)
        assert result == ["tokkyuu"]
    
    def test_switch_function_with_boolean(self):
        """switch関数（真偽値）のテスト"""
        node = {
            "function": "switch",
            "params": {
                "variable": "train.is_express",
                "cases": {
                    "true": ["express"],
                    "false": ["normal"],
                    "default": ["unknown"]
                }
            }
        }
        state = {"train": {"is_express": True}}
        components = {}
        result = resolve.resolve(node, state, components)
        assert result == ["express"]
    
    def test_switch_function_default_case(self):
        """switch関数（デフォルトケース）のテスト"""
        node = {
            "function": "switch",
            "params": {
                "variable": "train.type",
                "cases": {
                    "local": ["futsu"],
                    "default": ["other"]
                }
            }
        }
        state = {"train": {"type": "rapid"}}
        components = {}
        result = resolve.resolve(node, state, components)
        assert result == ["other"]
    
    def test_switch_function_none_value(self):
        """switch関数（None値）のテスト"""
        node = {
            "function": "switch",
            "params": {
                "variable": "train.missing_field",
                "cases": {
                    "something": ["value"],
                    "default": ["none_case"]
                }
            }
        }
        state = {"train": {}}
        components = {}
        result = resolve.resolve(node, state, components)
        assert result == ["none_case"]
    
    def test_loop_function(self):
        """loop関数のテスト"""
        node = {
            "function": "loop",
            "params": {
                "list_var": "stops",
                "item_template": ["{item.name}"]
            }
        }
        state = {
            "stops": [
                {"name": "tokyo"},
                {"name": "shinagawa"},
                {"name": "shin-yokohama"}
            ]
        }
        components = {}
        result = resolve.resolve(node, state, components)
        assert result == ["tokyo", "shinagawa", "shin-yokohama"]
    
    def test_loop_function_with_first_last(self):
        """loop関数（最初/最後の判定）のテスト"""
        node = {
            "function": "loop",
            "params": {
                "list_var": "stops",
                "item_template": [
                    {
                        "function": "switch",
                        "params": {
                            "variable": "item.is_first",
                            "cases": {
                                "true": ["first"],
                                "false": ["not_first"]
                            }
                        }
                    }
                ]
            }
        }
        state = {
            "stops": [
                {"name": "tokyo"},
                {"name": "shinagawa"}
            ]
        }
        components = {}
        result = resolve.resolve(node, state, components)
        assert result == ["first", "not_first"]
    
    def test_nested_structure(self):
        """ネストした構造のテスト"""
        node = [
            "start",
            {
                "function": "switch",
                "params": {
                    "variable": "type",
                    "cases": {
                        "A": [
                            "case_a",
                            {"function": "component", "params": {"id": "sub"}}
                        ],
                        "default": ["default_case"]
                    }
                }
            },
            "end"
        ]
        state = {"type": "A"}
        components = {"sub": ["sub1", "sub2"]}
        result = resolve.resolve(node, state, components)
        assert result == ["start", "case_a", "sub1", "sub2", "end"]
    
    def test_nested_dot_access(self):
        """深くネストされたドットアクセスのテスト"""
        node = "{train.info.departure.station.name}"
        state = {
            "train": {
                "info": {
                    "departure": {
                        "station": {
                            "name": "Tokyo"
                        }
                    }
                }
            }
        }
        components = {}
        result = resolve.resolve(node, state, components)
        assert result == ["Tokyo"]
    
    def test_empty_list(self):
        """空のリストのテスト"""
        node = []
        state = {}
        components = {}
        result = resolve.resolve(node, state, components)
        assert result == []
    
    def test_loop_with_empty_list(self):
        """空のリストでのloopのテスト"""
        node = {
            "function": "loop",
            "params": {
                "list_var": "stops",
                "item_template": ["{item.name}"]
            }
        }
        state = {"stops": []}
        components = {}
        result = resolve.resolve(node, state, components)
        assert result == []


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
