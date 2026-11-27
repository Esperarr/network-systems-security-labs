#include <iostream>
#include <vector>
#include <queue>
#include <climits>
using namespace std;

struct Router {
    int processing_delay;
    int queuing_delay;
    int transmission_delay;
};

struct Edge {
    int to;
    int propagation_delay;
};

class LinkState {
private:
    int n;  // 节点数
    vector<Router> routers;
    vector<vector<Edge>> graph;
    // 计算从路由器A到B的总延迟
    int calculateDelay(int from, int to, int propagation_delay) {
        return routers[from].processing_delay + 
               routers[from].queuing_delay + 
               routers[from].transmission_delay + 
               propagation_delay;
    }
public:
    LinkState(int nodes) : n(nodes) {
        routers.resize(n);
        graph.resize(n);
    }
    void addRouter(int id, int p, int q, int t) {
        routers[id] = {p, q, t};
    }
    void addEdge(int from, int to, int delay) {
        graph[from].push_back({to, delay});
        graph[to].push_back({from, delay});  // 无向图
    }
    vector<int> findShortestPaths(int source) {
        vector<int> dist(n, INT_MAX);
        vector<bool> visited(n, false);
        // 源节点到自身的距离应该是0，因为不需要发送数据包
        dist[source] = 0;
        for (int i = 0; i < n; i++) {
            // 找到未访问的距离最小的节点
            int u = -1;
            for (int j = 0; j < n; j++) {
                if (!visited[j] && (u == -1 || dist[j] < dist[u])) {
                    u = j;
                }
            }
            if (u == -1) break;
            visited[u] = true;
            // 更新相邻节点的距离
            for (const Edge& edge : graph[u]){
                int v = edge.to;
                int delay = calculateDelay(u, v, edge.propagation_delay);
                if (dist[u] + delay < dist[v]) {
                    dist[v] = dist[u] + delay;
                }
            }
        }
        return dist;
    }
};

int main() {
    freopen("LS.in", "r", stdin);
    freopen("LS.out", "w", stdout);
    int n, m;
    cin >> n >> m;
    LinkState ls(n);
    // 读取路由器信息
    for (int i = 0; i < n; i++) {
        int p, q, t;
        cin >> p >> q >> t;
        ls.addRouter(i, p, q, t);
    }
    // 读取边信息
    for (int i = 0; i < m; i++) {
        int x, y, z;
        cin >> x >> y >> z;
        ls.addEdge(x-1, y-1, z);  // 转换为0-based索引
    }
    int source;
    cin >> source;
    source--;  // 转换为0-based索引
    vector<int> distances = ls.findShortestPaths(source);
    // 输出结果
    for (int i = 0; i < n; i++) {
        cout << distances[i] << endl;
    }
    return 0;
}