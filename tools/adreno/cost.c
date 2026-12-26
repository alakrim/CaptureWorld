// compiles pairs of shaders with the driver and prints what the driver says each half costs
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <GLES3/gl32.h>
#include <GLES2/gl2ext.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define GL_GLEXT_PROTOTYPES 1
#define glAttachShader ((PFNGLATTACHSHADERPROC)eglGetProcAddress("glAttachShader"))
#define glCompileShader ((PFNGLCOMPILESHADERPROC)eglGetProcAddress("glCompileShader"))
#define glCreateProgram ((PFNGLCREATEPROGRAMPROC)eglGetProcAddress("glCreateProgram"))
#define glCreateShader ((PFNGLCREATESHADERPROC)eglGetProcAddress("glCreateShader"))
#define glDebugMessageCallback ((PFNGLDEBUGMESSAGECALLBACKPROC)eglGetProcAddress("glDebugMessageCallback"))
#define glDebugMessageControl ((PFNGLDEBUGMESSAGECONTROLPROC)eglGetProcAddress("glDebugMessageControl"))
#define glDeleteProgram ((PFNGLDELETEPROGRAMPROC)eglGetProcAddress("glDeleteProgram"))
#define glEnable ((PFNGLENABLEPROC)eglGetProcAddress("glEnable"))
#define glGetProgramInfoLog ((PFNGLGETPROGRAMINFOLOGPROC)eglGetProcAddress("glGetProgramInfoLog"))
#define glGetProgramiv ((PFNGLGETPROGRAMIVPROC)eglGetProcAddress("glGetProgramiv"))
#define glGetShaderInfoLog ((PFNGLGETSHADERINFOLOGPROC)eglGetProcAddress("glGetShaderInfoLog"))
#define glGetShaderiv ((PFNGLGETSHADERIVPROC)eglGetProcAddress("glGetShaderiv"))
#define glGetString ((PFNGLGETSTRINGPROC)eglGetProcAddress("glGetString"))
#define glLinkProgram ((PFNGLLINKPROGRAMPROC)eglGetProcAddress("glLinkProgram"))
#define glShaderSource ((PFNGLSHADERSOURCEPROC)eglGetProcAddress("glShaderSource"))
static const char *who;
static void GL_APIENTRY say(GLenum s, GLenum t, GLuint i, GLenum v, GLsizei n, const GLchar *m, const void *u) { if (strstr(m, " inst") || getenv("ALL")) printf("%s\t%s\n", who, m); }
static char *rd(const char *p) { FILE *f = fopen(p, "rb"); if (!f) return 0; fseek(f, 0, SEEK_END); long n = ftell(f); rewind(f); char *b = calloc(n + 1, 1); fread(b, 1, n, f); fclose(f); return b; }
int main(int c, char **a) {
	PFNEGLGETPLATFORMDISPLAYEXTPROC get = (void *)eglGetProcAddress("eglGetPlatformDisplayEXT"); EGLDisplay d = get(EGL_PLATFORM_SURFACELESS_MESA, EGL_DEFAULT_DISPLAY, 0);
	if (!eglInitialize(d, 0, 0)) { puts("no egl"); return 1; } eglBindAPI(EGL_OPENGL_ES_API);
	EGLint ca[] = {EGL_RENDERABLE_TYPE, EGL_OPENGL_ES3_BIT, EGL_SURFACE_TYPE, 0, EGL_NONE}; EGLConfig cf; EGLint n; eglChooseConfig(d, ca, &cf, 1, &n);
	EGLint xa[] = {EGL_CONTEXT_CLIENT_VERSION, 3, EGL_CONTEXT_OPENGL_DEBUG, EGL_TRUE, EGL_NONE}; EGLContext x = eglCreateContext(d, cf, 0, xa); if (!eglMakeCurrent(d, 0, 0, x)) { puts("no context"); return 1; }
	fprintf(stderr, "%s\n", glGetString(GL_RENDERER)); glEnable(GL_DEBUG_OUTPUT); glEnable(GL_DEBUG_OUTPUT_SYNCHRONOUS); glDebugMessageControl(GL_DONT_CARE, GL_DONT_CARE, GL_DONT_CARE, 0, 0, GL_TRUE); glDebugMessageCallback(say, 0); { PFNGLGETERRORPROC ge = (void *)eglGetProcAddress("glGetError"); fprintf(stderr, "%s error %x\n", glGetString(GL_VERSION), ge()); }
	for (int i = 1; i < c; i++) {
		char p[2][600]; snprintf(p[0], 600, "%s.vert", a[i]); snprintf(p[1], 600, "%s.frag", a[i]); GLuint g = glCreateProgram(); who = strrchr(a[i], '/') ? strrchr(a[i], '/') + 1 : a[i]; GLint ok; char log[2000];
		for (int k = 0; k < 2; k++) { char *t = rd(p[k]); if (!t) continue; GLuint s = glCreateShader(k ? GL_FRAGMENT_SHADER : GL_VERTEX_SHADER); glShaderSource(s, 1, (const char **)&t, 0); glCompileShader(s); glGetShaderiv(s, GL_COMPILE_STATUS, &ok); if (!ok) { glGetShaderInfoLog(s, 2000, 0, log); fprintf(stderr, "%s %d: %.300s\n", who, k, log); } glAttachShader(g, s); free(t); }
		glLinkProgram(g); glGetProgramiv(g, GL_LINK_STATUS, &ok); if (!ok) { glGetProgramInfoLog(g, 2000, 0, log); fprintf(stderr, "%s link: %.300s\n", who, log); } glDeleteProgram(g);
	}
	return 0;
}
