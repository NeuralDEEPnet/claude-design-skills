// tiny z-buffer rasterizer: per-vertex normals, Phong-style paint shading with sky reflection
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct { float x, y, z, nx, ny, nz, wx, wy, wz; } V;
int main(int argc, char **argv) {
  int W = atoi(argv[1]), H = atoi(argv[2]);
  FILE *f = fopen(argv[3], "rb"); int nt; fread(&nt, 4, 1, f);
  float cam[3]; fread(cam, 4, 3, f);
  V *v = malloc(sizeof(V) * 3 * nt); float *col = malloc(12 * nt); float *mat = malloc(4 * nt);
  fread(v, sizeof(V), 3 * nt, f); fread(col, 12, nt, f); fread(mat, 4, nt, f); fclose(f);
  float *zb = malloc(4 * W * H); float *img = malloc(12 * W * H);
  for (int i = 0; i < W * H; i++) { zb[i] = 1e30f; float t = (float)(i / W) / H;
    img[3*i] = 0.93f - 0.10f*t; img[3*i+1] = 0.95f - 0.09f*t; img[3*i+2] = 0.98f - 0.07f*t; }
  float L1[3] = {-0.45f, -0.55f, 0.70f}, L2[3] = {0.6f, 0.3f, 0.45f};
  float n1 = sqrtf(L1[0]*L1[0]+L1[1]*L1[1]+L1[2]*L1[2]); for (int k=0;k<3;k++) L1[k]/=n1;
  float n2 = sqrtf(L2[0]*L2[0]+L2[1]*L2[1]+L2[2]*L2[2]); for (int k=0;k<3;k++) L2[k]/=n2;
  for (int t = 0; t < nt; t++) {
    V *a = &v[3*t], *b = &v[3*t+1], *c = &v[3*t+2];
    float area = (b->x - a->x)*(c->y - a->y) - (c->x - a->x)*(b->y - a->y);
    if (fabsf(area) < 1e-9f) continue;
    int x0 = (int)fmaxf(0, floorf(fminf(a->x, fminf(b->x, c->x)))), x1 = (int)fminf(W-1, ceilf(fmaxf(a->x, fmaxf(b->x, c->x))));
    int y0 = (int)fmaxf(0, floorf(fminf(a->y, fminf(b->y, c->y)))), y1 = (int)fminf(H-1, ceilf(fmaxf(a->y, fmaxf(b->y, c->y))));
    for (int py = y0; py <= y1; py++) for (int px = x0; px <= x1; px++) {
      float sx = px + 0.5f, sy = py + 0.5f;
      float w0 = ((b->x - sx)*(c->y - sy) - (c->x - sx)*(b->y - sy)) / area;
      float w1 = ((c->x - sx)*(a->y - sy) - (a->x - sx)*(c->y - sy)) / area;
      float w2 = 1 - w0 - w1;
      if (w0 < 0 || w1 < 0 || w2 < 0) continue;
      float z = w0*a->z + w1*b->z + w2*c->z; int id = py*W + px;
      if (z >= zb[id]) continue; zb[id] = z;
      float nx = w0*a->nx + w1*b->nx + w2*c->nx, ny = w0*a->ny + w1*b->ny + w2*c->ny, nz = w0*a->nz + w1*b->nz + w2*c->nz;
      float nl = sqrtf(nx*nx+ny*ny+nz*nz); nx/=nl; ny/=nl; nz/=nl;
      float px3 = w0*a->wx + w1*b->wx + w2*c->wx, py3 = w0*a->wy + w1*b->wy + w2*c->wy, pz3 = w0*a->wz + w1*b->wz + w2*c->wz;
      float vx = cam[0]-px3, vy = cam[1]-py3, vz = cam[2]-pz3, vl = sqrtf(vx*vx+vy*vy+vz*vz); vx/=vl; vy/=vl; vz/=vl;
      if (nx*vx + ny*vy + nz*vz < 0) { nx=-nx; ny=-ny; nz=-nz; }
      float d1 = fmaxf(0, nx*L1[0]+ny*L1[1]+nz*L1[2]), d2 = fmaxf(0, nx*L2[0]+ny*L2[1]+nz*L2[2]);
      float dn = nx*vx+ny*vy+nz*vz; float rx = 2*dn*nx - vx, ry = 2*dn*ny - vy, rz = 2*dn*nz - vz;
      float sky = 0.5f + 0.5f*rz;                      // reflected environment: bright above, dark below
      float env = rz > 0.05f ? 0.55f + 0.45f*powf(sky, 3) : 0.10f + 0.25f*sky;
      if (rz > 0.0f && rz < 0.18f) env += 0.35f;         // horizon highlight band
      float s1 = powf(fmaxf(0, rx*L1[0]+ry*L1[1]+rz*L1[2]), 60), s2 = powf(fmaxf(0, rx*L2[0]+ry*L2[1]+rz*L2[2]), 30);
      float fres = 0.04f + 0.96f*powf(1 - fmaxf(0, dn), 5);
      float m = mat[t], gl = m;                          // gloss 0..1
      for (int k = 0; k < 3; k++) {
        float base = col[3*t+k];
        float diff = base * (0.22f + 0.62f*d1 + 0.22f*d2);
        float refl = gl * (0.10f + 0.55f*fres) * env + gl * (0.9f*s1 + 0.35f*s2);
        img[3*id+k] = fminf(1.0f, diff*(1 - 0.35f*gl) + refl);
      }
    }
  }
  FILE *o = fopen(argv[4], "wb"); fprintf(o, "P6\n%d %d\n255\n", W, H);
  unsigned char *row = malloc(3*W);
  for (int py = 0; py < H; py++) { for (int i = 0; i < 3*W; i++) row[i] = (unsigned char)(255*powf(fminf(1,fmaxf(0,img[3*py*W + i])), 1/1.15f)); fwrite(row, 1, 3*W, o); }
  fclose(o); return 0;
}
