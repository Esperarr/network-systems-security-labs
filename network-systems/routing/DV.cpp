#include <iostream>
#include <vector>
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

int main() {
    freopen("DV.in", "r", stdin);
    freopen("DV.out", "w", stdout);
    int n, m;
    cin >> n >> m;
    vector<Router> routers(n);
    for (int i = 0; i < n; i++) {
        int p, q, t;
        cin >> p >> q >> t;
        routers[i] = {p, q, t};
    }
    vector<vector<Edge>> graph(n);
    for (int i = 0; i < m; i++) {
        int x, y, z;
        cin >> x >> y >> z;
        x--; y--;  // 转换为0-based索引
        graph[x].push_back({y, z});
        graph[y].push_back({x, z});  // 无向图
    }
    int S, T;
    cin >> S >> T;
    S--; T--;  // 转换为0-based索引
    // 初始化距离向量表
    vector<vector<int>> dist(n, vector<int>(n, INT_MAX));
    // 初始化每个路由器到自身的距离为0
    for (int i = 0; i < n; i++) {
        dist[i][i] = 0;
    }
    // 初始化直接相连的路由器之间的距离
    for (int i = 0; i < n; i++) {
        for (const Edge& edge : graph[i]) {
            int j = edge.to;
            int delay = routers[i].processing_delay + routers[i].queuing_delay + 
                       routers[i].transmission_delay + edge.propagation_delay;
            dist[i][j] = delay;
        }
    }
    // 模拟距离向量交换过程
    bool updated = true;
    while (updated) {
        updated = false;
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < n; j++) {
                if (i == j) continue;
                for (const Edge& edge : graph[i]) {
                    int k = edge.to;
                    if (dist[k][j] != INT_MAX) {
                        int delay = routers[i].processing_delay + routers[i].queuing_delay + 
                                   routers[i].transmission_delay + edge.propagation_delay + dist[k][j];
                        if (delay < dist[i][j]) {
                            dist[i][j] = delay;
                            updated = true;
                        }
                    }
                }
            }
        }
    }
    // 输出S到T的最小延迟
    cout << dist[S][T] << endl;
    return 0;
}