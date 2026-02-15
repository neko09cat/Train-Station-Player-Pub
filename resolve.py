import json

# ドットアクセスを可能にするための簡易クラス
class Map(dict):
    def __init__(self, *args, **kwargs):
        super(Map, self).__init__(*args, **kwargs)
        for key, value in self.items():
            if isinstance(value, dict):
                self[key] = Map(value)
    def __getattr__(self, item):
        return self.get(item)

def resolve(node, state, components):
    if not isinstance(state, Map):
        state = Map(state)

    if isinstance(node, str):
        try:
            return [node.format(**state)]
        except Exception:
            return [node]
    
    if isinstance(node, list):
        result = []
        for item in node:
            result.extend(resolve(item, state, components))
        return result

    if isinstance(node, dict):
        func = node.get("function")
        params = node.get("params", {})

        if func == "component":
            comp_id = params.get("id")
            return resolve(components.get(comp_id, []), state, components)

        if func == "switch":
            var_path = params.get("variable", "")
            val = state
            for part in var_path.split('.'):
                val = getattr(val, part, None)
                if val is None:
                    break
            
            # None の場合は "default" を使用
            if val is None:
                val = "default"
            
            # ブール値の場合は小文字の文字列に変換
            if isinstance(val, bool):
                val = str(val).lower()
            else:
                val = str(val)
            
            target = params.get("cases", {}).get(val, params.get("cases", {}).get("default", []))
            return resolve(target, state, components)

        if func == "loop":
            list_var = params.get("list_var")
            list_data = state
            for part in list_var.split('.'):
                list_data = getattr(list_data, part, [])
            
            loop_result = []
            for i, item_data in enumerate(list_data):
                local_item = Map(item_data) if isinstance(item_data, dict) else Map({"val": item_data})
                local_item["is_first"] = (i == 0)
                local_item["is_last"] = (i == len(list_data) - 1)
                
                local_state = Map(state.copy())
                local_state["item"] = local_item
                
                loop_result.extend(resolve(params.get("item_template", []), local_state, components))
            return loop_result

    return []
